"""Compile and execute the M2 worker in a Windows desktop STA COM process."""
from importlib.resources import files
import os
from pathlib import Path
import re
import shutil
import subprocess

from ...adapters.solidworks import _compiler, _interop_dir, _INTEROP_FILES, _template_path
from ..bundles import file_sha256
from ..contracts import parse
from ..errors import ContractError
from ..m2.module import write_once
from ..m2.native import OPERATIONS, NativeQueue, read_job, validate_receipt


def classify_worker_error(text):
    normalized = text.casefold()
    for needle, code in (
        ("host_busy", "host_busy"), ("host_not_ready", "host_not_ready"),
        ("0x80010105", "rpc_server_fault"), ("0x80010001", "rpc_call_rejected"),
        ("0x8001010a", "rpc_call_rejected"),
    ):
        if needle in normalized:
            return code
    return "cad_build_failed"


def _invoke(command, directory, name, timeout):
    try:
        output = subprocess.run(command, cwd=directory, timeout=timeout, capture_output=True, text=True,
                                encoding="utf-8", errors="replace")
    except subprocess.TimeoutExpired as exc:
        def string(value):
            return value.decode("utf-8", "replace") if isinstance(value, bytes) else (value or "")
        write_once(directory / f"{name}.json", {"timeout": timeout, "stdout": string(exc.stdout), "stderr": string(exc.stderr)})
        raise ContractError("host_timeout", "/result", f"{name} exceeded {timeout} seconds") from exc
    write_once(directory / f"{name}.json", {"exit_code": output.returncode, "stdout": output.stdout, "stderr": output.stderr})
    if output.returncode:
        text = (output.stderr.strip() or output.stdout.strip())[-5000:]
        code = classify_worker_error(text) if name == "execution" else "worker_compile_failed"
        raise ContractError(code, "/result", text)


def _measure_mesh_samples(mesh, sample_asset):
    import numpy as np
    from scipy.spatial import cKDTree

    data = mesh.read_bytes()
    count = int.from_bytes(data[80:84], "little")
    if count and len(data) == 84 + count * 50:
        facet = np.dtype([("normal", "<f4", (3,)), ("points", "<f4", (3, 3)), ("flags", "<u2")])
        triangles = np.frombuffer(data, dtype=facet, count=count, offset=84)["points"]
    else:
        rows = re.findall(rb"^\s*vertex\s+(\S+)\s+(\S+)\s+(\S+)\s*$", data, flags=re.MULTILINE)
        triangles = np.asarray(rows, dtype=float).reshape(-1, 3, 3)
    vertices = triangles.reshape(-1, 3)
    observed = np.asarray(parse(sample_asset.read_text(encoding="utf-8"))["sample_points_mm"], dtype=float)
    if not len(vertices) or observed.ndim != 2 or observed.shape[1] != 3 or not np.isfinite(observed).all():
        raise ContractError("geometry_readback", "/checks/mesh_body", "empty or invalid reopened vertices")
    distances, _ = cKDTree(vertices).query(observed, workers=1)
    return {"source_facets": len(triangles), "reopened_sample_count": len(observed),
            "vertex_error_mean_mm": float(np.mean(distances)), "vertex_error_p95_mm": float(np.percentile(distances, 95)),
            "vertex_error_max_mm": float(np.max(distances)), "vertex_sample_tolerance_mm": 0.01}


def run_job(path, *, part_template=None, assembly_template=None):
    path = Path(path).resolve(strict=True)
    job = read_job(path)
    if job["target"] != "solidworks":
        raise ContractError("invalid_job", "/target", "expected solidworks")
    if path.with_name("result.json").exists():
        return validate_receipt(path)
    lock = path.with_name(".solidworks.lock")
    with lock.open("x", encoding="ascii") as stream:
        stream.write(str(os.getpid()))
    try:
        work = path.parent / "worker"
        work.mkdir()
        interop = _interop_dir()
        bindings = [Path(shutil.copyfile(interop / filename, work / filename)) for filename in _INTEROP_FILES]
        baseline = files("cad_engineering_agent.adapters").joinpath("SolidWorksHost.cs").read_text(encoding="utf-8")
        declaration = "internal static class SolidWorksHost"
        if baseline.count(declaration) != 1:
            raise ContractError("worker_compile_failed", "/host", "baseline worker class declaration changed")
        base_source = work / "SolidWorksHost.cs"
        base_source.write_text(baseline.replace(declaration, "internal static partial class SolidWorksHost"), encoding="utf-8")
        source = Path(__file__).with_name("SolidWorksM2Host.cs")
        executable = work / "SolidWorksM2Host.exe"
        _invoke([str(_compiler()), "/nologo", "/platform:x64", "/target:exe", "/utf8output",
                 "/main:SolidWorksM2Entrypoint", f"/out:{executable}", "/reference:System.Web.Extensions.dll",
                 *(f"/reference:{file}" for file in bindings), str(base_source), str(source)], work, "compile", 60)
        raw = work / "readback.json"
        _invoke([str(executable), str(path), str(raw), _template_path(part_template, ".prtdot"),
                 _template_path(assembly_template, ".asmdot")], work, "execution", 300)
        measured = parse(raw.read_text(encoding="utf-8"))
        artifacts = []
        for filename in measured["artifacts"]:
            if not isinstance(filename, str) or Path(filename).name != filename:
                raise ContractError("unsafe_asset_path", "/artifacts", str(filename))
            candidate = path.parent / filename
            if candidate.is_symlink() or not candidate.is_file():
                raise ContractError("unsafe_asset_path", "/artifacts", filename)
            kind = {".step": "step", ".json": "report"}.get(candidate.suffix.lower(), "native")
            artifacts.append({"relative_path": filename, "kind": kind, "sha256": file_sha256(candidate)})
        checks = measured["checks"]
        mesh_check = checks.get("mesh_body", {})
        if mesh_check.get("status") == "pass" and mesh_check.get("sample_artifact"):
            sample_name = mesh_check["sample_artifact"]
            if sample_name not in {row["relative_path"] for row in artifacts if row["kind"] == "report"}:
                raise ContractError("unresolved_reference", "/checks/mesh_body", "mesh sample artifact missing")
            mesh_check.update(_measure_mesh_samples(path.parent / job["mesh_file"], path.parent / sample_name))
            if mesh_check["vertex_error_max_mm"] > mesh_check["vertex_sample_tolerance_mm"]:
                mesh_check.update(status="fail", detail="Sample of reopened mesh vertices exceeds nearest input vertex tolerance.")
        status = "ok" if all(checks.get(op, {}).get("status") == "pass" for op in OPERATIONS) else "partial"
        result = {key: job[key] for key in ("target", "attempt_id", "job_digest")}
        result.update(status=status, host_version=measured["host_version"], readback=measured["readback"],
                      checks=checks, artifacts=artifacts)
        write_once(path.with_name("result.json"), result)
        return validate_receipt(path)
    except (OSError, ValueError, RuntimeError) as error:
        if path.with_name("result.json").exists():
            raise
        return NativeQueue.failure(path, getattr(error, "code", "cad_build_failed"), str(error))
    finally:
        lock.unlink()
