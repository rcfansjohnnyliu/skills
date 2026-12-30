"""Run the SolidWorks desktop COM adapter in an isolated STA worker."""

from importlib.resources import files
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from ..mds import digest as mds_digest, validate
from ..native import file_sha256


_INTEROP_FILES = ("SolidWorks.Interop.sldworks.dll", "SolidWorks.Interop.swconst.dll")


def run_job(job_path: Path, *, part_template: Path | None = None,
            assembly_template: Path | None = None) -> dict:
    """Build a SolidWorks job in its attempt directory and publish result.json."""
    job_path = Path(job_path).resolve(strict=True)
    job = json.loads(job_path.read_text(encoding="utf-8"))
    if not isinstance(job, dict) or job.get("target") != "solidworks" or job.get("schema_version") != "0.1":
        raise ValueError("Expected a SolidWorks V0.1 job")
    digest = job.get("mds_sha256")
    if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
        raise ValueError("SolidWorks job requires a hexadecimal MDS SHA-256")

    directory = job_path.parent
    result_path = directory / "result.json"
    lock = directory / ".sw-job.lock"
    with lock.open("x", encoding="utf-8"):
        pass
    try:
        if result_path.exists():
            raise FileExistsError(f"An attempt already has result.json: {result_path}")
        identity = {"target": "solidworks", "mds_sha256": digest}
        if "attempt_id" in job:
            identity["attempt_id"] = job["attempt_id"]
        try:
            mds = validate(job.get("mds"))
            if mds_digest(mds) != digest:
                raise ValueError("SolidWorks job MDS does not match its issued SHA-256")
            revision = job.get("revision")
            if job.get("export_surface"):
                measurements = _invoke(directory, mds, part_template, assembly_template, export_surface=True)
            elif revision is None:
                measurements = _invoke(directory, mds, part_template, assembly_template)
            else:
                measurements = _invoke(directory, mds, part_template, assembly_template, revision=revision)
            result = {**measurements, **identity}
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
            result = {**identity, "error": str(error)}
        staging_path = directory / ".sw-result.tmp"
        try:
            with staging_path.open("x", encoding="utf-8") as stream:
                json.dump(result, stream, indent=2, ensure_ascii=False, allow_nan=False)
                stream.write("\n")
            staging_path.replace(result_path)
        finally:
            staging_path.unlink(missing_ok=True)
        return result
    finally:
        lock.unlink()


def _compiler() -> Path:
    root = Path(os.environ.get("SystemRoot", r"C:\Windows"))
    compiler = root / "Microsoft.NET" / "Framework64" / "v4.0.30319" / "csc.exe"
    if not compiler.is_file():
        raise RuntimeError("The 64-bit Windows .NET Framework C# compiler was not found")
    return compiler


def _interop_dir() -> Path:
    if os.name != "nt":
        raise RuntimeError("The SolidWorks adapter requires Windows and SolidWorks desktop")

    explicit = os.environ.get("CAD_AGENT_SOLIDWORKS_INTEROP_DIR")
    if explicit:
        candidates = [Path(explicit)]
    else:
        import winreg

        try:
            clsid = winreg.QueryValue(winreg.HKEY_CLASSES_ROOT, r"SldWorks.Application\CLSID")
            local_server = winreg.QueryValue(winreg.HKEY_CLASSES_ROOT, rf"CLSID\{clsid}\LocalServer32")
        except FileNotFoundError as exc:
            raise RuntimeError("SolidWorks desktop is not registered for COM") from exc
        match = re.fullmatch(r'\s*"?(.+?\.exe)"?(?:\s+.*)?', local_server, flags=re.IGNORECASE)
        if not match:
            raise RuntimeError("Cannot locate the registered SolidWorks executable")
        install_dir = Path(match[1]).parent
        candidates = [install_dir, install_dir / "api" / "redist"]

    for candidate in candidates:
        if all((candidate / name).is_file() for name in _INTEROP_FILES):
            return candidate
    raise RuntimeError("SolidWorks interop DLLs were not found. Set CAD_AGENT_SOLIDWORKS_INTEROP_DIR "
                       "to the installed directory containing sldworks and swconst interop DLLs.")


def _template_path(template: Path | None, suffix: str) -> str:
    if template is None:
        return ""
    path = Path(template).resolve(strict=True)
    if path.suffix.lower() != suffix or not path.is_file():
        raise ValueError(f"Expected a SolidWorks {suffix} template: {path}")
    return str(path)


def _invoke(directory: Path, mds: dict, part_template: Path | None, assembly_template: Path | None,
            *, revision: dict | None = None, export_surface: bool = False) -> dict:
    interop = _interop_dir()
    compiler = _compiler()
    part = _template_path(part_template, ".prtdot")
    assembly = _template_path(assembly_template, ".asmdot")
    with tempfile.TemporaryDirectory(prefix=".sw-host-", dir=directory) as scratch:
        working = Path(scratch)
        dependencies = [Path(shutil.copyfile(interop / name, working / name)) for name in _INTEROP_FILES]
        source = working / "SolidWorksHost.cs"
        source.write_bytes(files(__package__).joinpath(source.name).read_bytes())
        executable = working / "SolidWorksHost.exe"
        _command([
            str(compiler), "/nologo", "/platform:x64", "/target:exe", "/utf8output",
            f"/out:{executable}", "/reference:System.Web.Extensions.dll",
            *(f"/reference:{dependency}" for dependency in dependencies), str(source),
        ], working, "compile SolidWorks worker", timeout=60)

        report = working / "measurements.json"
        snapshot = working / "validated-mds.json"
        snapshot.write_text(json.dumps(mds, ensure_ascii=True, allow_nan=False), encoding="utf-8")
        arguments = [str(executable), str(snapshot), str(report), part, assembly, str(directory)]
        if export_surface:
            arguments.append("surface")
        if revision is not None:
            original = Path(revision["path"]).resolve(strict=True)
            if original.suffix.lower() != ".sldprt" or file_sha256(original) != revision["sha256"]:
                raise ValueError("SolidWorks revision source artifact differs from the verified file")
            copy = working / "revision-source.SLDPRT"
            shutil.copyfile(original, copy)
            if file_sha256(copy) != revision["sha256"]:
                raise ValueError("SolidWorks revision source changed during the copy")
            arguments.extend((str(copy), revision["sha256"]))
        _command(arguments, working, "run SolidWorks COM worker", timeout=300)
        measurements = json.loads(report.read_text(encoding="utf-8"))
        if (not isinstance(measurements, dict)
                or not {"host_version", "artifacts", "parts", "occurrences"} <= measurements.keys()
                or measurements.get("measurement_version") != "0.2"
                or measurements.get("readback") != "reopened_native"):
            raise ValueError("SolidWorks worker did not return the required native measurements")
        measurements["artifact_sha256"] = _artifact_hashes(directory, measurements["artifacts"])
        if export_surface:
            measurements["surface_sha256"] = file_sha256(directory / "mesh.stl")
        return measurements


def _artifact_hashes(directory: Path, artifacts: list[str]) -> dict[str, str]:
    hashes = {}
    for name in artifacts:
        relative = Path(name)
        if relative.name != name or relative.suffix.lower() not in {".sldprt", ".sldasm"}:
            raise ValueError(f"Unexpected SolidWorks artifact path: {name}")
        path = (directory / relative).resolve(strict=True)
        if path.parent != directory or not path.is_file() or not path.stat().st_size:
            raise ValueError(f"Missing, empty or external SolidWorks artifact: {name}")
        hashes[name] = file_sha256(path)
    return hashes


def _command(argv: list[str], directory: Path, action: str, timeout: int) -> None:
    try:
        process = subprocess.run(argv, cwd=directory, capture_output=True, text=True, encoding="utf-8",
                                 errors="replace", timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError(f"Could not {action} within {timeout}s. Check the SolidWorks desktop for prompts.") from exc
    if process.returncode:
        diagnostics = (process.stderr.strip() or process.stdout.strip())[-4000:]
        raise RuntimeError(f"Could not {action} (exit {process.returncode}): {diagnostics}")
