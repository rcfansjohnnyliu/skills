"""Durable M2 desktop plans, review fingerprints and finite verified attempts."""
from contextlib import contextmanager
from datetime import UTC, datetime
from hashlib import sha256
import json
from pathlib import Path
import re
from shutil import copyfileobj
import sqlite3
from tempfile import NamedTemporaryFile

from .. import SCHEMA_VERSION
from ..bundles import file_sha256, publish_file, relative_asset_path
from ..contracts import canonical_bytes, parse
from ..errors import ContractError
from .module import write_once


HOSTS = ("fusion", "solidworks")
OPERATIONS = ("native_solid", "mesh_body", "graphics_body", "native_surface", "surface_patch", "hybrid_assembly",
              "step_export")
RETRYABLE = frozenset(("host_busy", "host_not_ready", "rpc_call_rejected", "rpc_server_fault", "host_timeout"))
_MODES = ("hybrid", "staged_review")
_HEX = re.compile(r"^[0-9a-f]{64}$")


def _digest(value):
    return sha256(canonical_bytes(value)).hexdigest()


def _number(value, *, length=False):
    if type(value) not in (int, float) or not (-1e7 <= value <= 1e7) or (length and value <= 0):
        raise ContractError("invalid_geometry", "/dimensions", str(value))


def _dimensions(item, keys):
    if not isinstance(item, dict) or set(item) != {*keys, "origin_mm"}:
        raise ContractError("invalid_geometry", "/dimensions", f"expected {keys} and origin_mm")
    point = item["origin_mm"]
    if not isinstance(point, (list, tuple)) or len(point) != 3:
        raise ContractError("invalid_geometry", "/dimensions/origin_mm", "expected a three-vector")
    for value in point:
        _number(value)
    for key in keys:
        _number(item[key], length=True)
    return {**item, "origin_mm": list(point)}


def _write_bytes(path, blob):
    with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
        stream.write(blob)
    try:
        publish_file(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def _copy_checked(source, destination, digest):
    if destination.exists():
        if destination.is_symlink() or file_sha256(destination) != digest:
            raise ContractError("digest_mismatch", "/mesh_sha256", destination.name)
        return
    with source.open("rb") as incoming, NamedTemporaryFile(dir=destination.parent, delete=False) as stream:
        temporary = Path(stream.name)
        copyfileobj(incoming, stream)
    try:
        if file_sha256(temporary) != digest:
            raise ContractError("digest_mismatch", "/mesh_sha256", source.name)
        publish_file(temporary, destination)
    finally:
        temporary.unlink(missing_ok=True)


def read_job(path):
    path = Path(path)
    job = parse(path.read_text(encoding="utf-8"))
    expected = {"schema_version", "kind", "target", "attempt_id", "job_digest", "mesh_file", "mesh_sha256",
                "solid", "surface", "operations"}
    if (set(job) != expected or job["schema_version"] != SCHEMA_VERSION or job["kind"] != "m2_native_job"
            or job["target"] not in HOSTS or job["mesh_file"] != "input.stl"
            or job["operations"] != list(OPERATIONS) or not isinstance(job["mesh_sha256"], str)
            or not _HEX.fullmatch(job["mesh_sha256"]) or not isinstance(job["attempt_id"], str)
            or not re.fullmatch(rf"n-[0-9a-f]{{24}}:{job['target']}:[1-3]", job["attempt_id"])):
        raise ContractError("invalid_job", "/", "unexpected native job shape")
    _dimensions(job["solid"], ("width_mm", "depth_mm", "height_mm"))
    _dimensions(job["surface"], ("width_mm", "depth_mm"))
    signed = canonical_bytes({key: value for key, value in job.items() if key != "job_digest"})
    if signed != path.with_name("job_payload.json").read_bytes() or sha256(signed).hexdigest() != job["job_digest"]:
        raise ContractError("digest_mismatch", "/job_digest", "job and canonical payload differ")
    mesh = path.parent / job["mesh_file"]
    if mesh.is_symlink() or file_sha256(mesh) != job["mesh_sha256"]:
        raise ContractError("digest_mismatch", "/mesh_sha256", "host input mesh changed")
    return job


def validate_receipt(job_path):
    path = Path(job_path)
    job = read_job(path)
    result = parse(path.with_name("result.json").read_text(encoding="utf-8"))
    for key in ("target", "attempt_id", "job_digest"):
        if result.get(key) != job[key]:
            raise ContractError("stale_receipt", f"/{key}", "another desktop attempt generated this report")
    status = result.get("status")
    checks, artifacts = result.get("checks"), result.get("artifacts")
    if status not in ("ok", "partial", "failed") or not isinstance(checks, dict) or not isinstance(artifacts, list):
        raise ContractError("invalid_receipt", "/", "result lacks operation status or artifact list")
    seen = set()
    kinds = set()
    for artifact in artifacts:
        if not isinstance(artifact, dict) or set(artifact) != {"relative_path", "kind", "sha256"}:
            raise ContractError("invalid_receipt", "/artifacts", "invalid artifact record")
        name = relative_asset_path(artifact["relative_path"])
        file = path.parent / name
        if len(name.parts) != 1 or file.is_symlink() or name.as_posix().casefold() in seen:
            raise ContractError("unsafe_asset_path", "/artifacts", name.as_posix())
        seen.add(name.as_posix().casefold())
        kind = artifact["kind"]
        kinds.add(kind)
        suffix = file.suffix.casefold()
        native_suffix = (".f3d",) if job["target"] == "fusion" else (".sldprt", ".sldasm")
        if (kind not in ("native", "step", "report") or kind == "native" and suffix not in native_suffix
                or kind == "step" and suffix not in (".step", ".stp")):
            raise ContractError("invalid_receipt", "/artifacts", f"{name} is invalid for {kind}")
        if not file.is_file() or not file.stat().st_size or file_sha256(file) != artifact["sha256"]:
            raise ContractError("digest_mismatch", "/artifacts", name.as_posix())
    for operation, check in checks.items():
        if (operation not in OPERATIONS or not isinstance(check, dict) or
                check.get("status") not in ("pass", "fail", "not_verified") or not isinstance(check.get("detail"), str)):
            raise ContractError("invalid_receipt", "/checks", operation)
        if check["status"] == "pass":
            if result.get("readback") != "reopened_native" or not result.get("host_version") or "native" not in kinds:
                raise ContractError("native_readback_required", "/checks", operation)
            if operation == "step_export" and "step" not in kinds:
                raise ContractError("invalid_receipt", "/checks", "STEP artifact is missing")
    all_passed = all(checks.get(op, {}).get("status") == "pass" for op in OPERATIONS)
    if (status == "ok") != all_passed or (status == "failed" and any(c["status"] == "pass" for c in checks.values())):
        raise ContractError("invalid_receipt", "/status", "status contradicts the operation evidence")
    return result


class NativeQueue:
    def __init__(self, workspace):
        self.root = Path(workspace).resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        self.database = self.root / "native.sqlite3"
        with self._connection() as db:
            db.execute("CREATE TABLE IF NOT EXISTS runs (id TEXT PRIMARY KEY, value TEXT NOT NULL)")

    @contextmanager
    def _connection(self):
        connection = sqlite3.connect(self.database, timeout=15)
        try:
            with connection:
                connection.execute("BEGIN IMMEDIATE")
                yield connection
        finally:
            connection.close()

    def _state(self, db, run_id):
        row = db.execute("SELECT value FROM runs WHERE id=?", (run_id,)).fetchone()
        if row is None:
            raise ContractError("run_not_found", "/run_id", run_id)
        return parse(row[0])

    def _save(self, db, state):
        db.execute("INSERT OR REPLACE INTO runs VALUES (?, ?)", (state["id"], json.dumps(state, ensure_ascii=True)))

    def prepare(self, mesh, solid, surface, *, targets=HOSTS, mode="hybrid", requires_review=False, max_attempts=2):
        path = Path(mesh).resolve(strict=True)
        if not path.is_file() or path.suffix.casefold() != ".stl" or not path.stat().st_size:
            raise ContractError("invalid_geometry", "/mesh_file", "expected a nonempty millimetre STL")
        targets = tuple(dict.fromkeys(targets))
        if (not targets or set(targets) - set(HOSTS) or mode not in _MODES or type(max_attempts) is not int
                or not 1 <= max_attempts <= 3 or type(requires_review) is not bool):
            raise ContractError("invalid_plan", "/", "unknown host, mode or retry limit")
        plan = {"mesh_sha256": file_sha256(path), "solid": _dimensions(solid, ("width_mm", "depth_mm", "height_mm")),
                "surface": _dimensions(surface, ("width_mm", "depth_mm")), "targets": sorted(targets),
                "operations": list(OPERATIONS), "requires_review": requires_review,
                "max_attempts": max_attempts, "initial_mode": mode, "units": "mm", "policy_version": "m2-native-1"}
        digest = _digest(plan)
        run_id = "n-" + digest[:24]
        with self._connection() as db:
            existing = db.execute("SELECT value FROM runs WHERE id=?", (run_id,)).fetchone()
            if existing:
                if parse(existing[0])["plan_sha256"] != digest:
                    raise ContractError("operation_conflict", "/plan_sha256", run_id)
                return run_id
            folder = self.root / run_id
            folder.mkdir(exist_ok=True)
            _copy_checked(path, folder / "input.stl", plan["mesh_sha256"])
            try:
                write_once(folder / "plan.json", plan)
            except FileExistsError:
                if parse((folder / "plan.json").read_text(encoding="utf-8")) != plan:
                    raise ContractError("operation_conflict", "/plan_sha256", run_id)
            self._save(db, {"id": run_id, "plan_sha256": digest, "plan": plan, "mode": mode, "approval": None,
                            "attempts": {target: 1 for target in targets}})
        return run_id

    def status(self, run_id):
        with self._connection() as db:
            return self._state(db, run_id)

    def mode(self, run_id, mode):
        if mode not in _MODES:
            raise ContractError("invalid_mode", "/mode", str(mode))
        with self._connection() as db:
            state = self._state(db, run_id)
            state["mode"] = mode
            self._save(db, state)
            return state

    def approve(self, run_id, fingerprint, *, actor):
        with self._connection() as db:
            state = self._state(db, run_id)
            if fingerprint != state["plan_sha256"] or not isinstance(actor, str) or not actor.strip():
                raise ContractError("invalid_approval", "/approval", "approval must bind the current plan and an actor")
            if state["approval"] is None:
                state["approval"] = {"actor": actor.strip(), "fingerprint": fingerprint,
                                     "approved_at": datetime.now(UTC).isoformat()}
                self._save(db, state)
            return state["approval"]

    def _job_path(self, state, target):
        if target not in state["attempts"]:
            raise ContractError("unknown_host", "/target", target)
        return self.root / state["id"] / target / f"attempt-{state['attempts'][target]}" / "job.json"

    def _issue(self, state, target):
        path = self._job_path(state, target)
        plan = state["plan"]
        job = {"schema_version": SCHEMA_VERSION, "kind": "m2_native_job", "target": target,
               "attempt_id": f"{state['id']}:{target}:{state['attempts'][target]}", "mesh_file": "input.stl",
               **{key: plan[key] for key in ("solid", "surface", "operations", "mesh_sha256")}}
        signed = canonical_bytes(job)
        job["job_digest"] = sha256(signed).hexdigest()
        if path.exists():
            if read_job(path) != job:
                raise ContractError("digest_mismatch", "/job_digest", "issued job does not match the frozen plan")
            return path
        if (state["mode"] == "staged_review" or plan["requires_review"]) and not state["approval"]:
            raise ContractError("review_required", "/approval", state["plan_sha256"])
        path.parent.mkdir(parents=True, exist_ok=True)
        _copy_checked(self.root / state["id"] / "input.stl", path.with_name("input.stl"), plan["mesh_sha256"])
        payload = path.with_name("job_payload.json")
        if not payload.exists():
            _write_bytes(payload, signed)
        elif payload.read_bytes() != signed:
            raise ContractError("digest_mismatch", "/job_digest", "issued payload differs")
        write_once(path, job)
        return path

    def issue(self, run_id, target):
        with self._connection() as db:
            return self._issue(self._state(db, run_id), target)

    def collect(self, run_id, target):
        with self._connection() as db:
            state = self._state(db, run_id)
            path = self._job_path(state, target)
            if not path.is_file():
                raise ContractError("job_not_issued", "/attempt", target)
            return validate_receipt(self._issue(state, target))

    def retry(self, run_id, target, *, host_confirmed_idle=False):
        with self._connection() as db:
            state = self._state(db, run_id)
            if not self._job_path(state, target).is_file():
                raise ContractError("job_not_issued", "/attempt", target)
            first = validate_receipt(self._issue(state, target))
            if first["status"] != "failed" or first.get("error_code") not in RETRYABLE:
                raise ContractError("retry_ineligible", "/status", "only explicitly transient host failures qualify")
            if first.get("error_code") == "host_timeout" and not host_confirmed_idle:
                raise ContractError("host_state_unknown", "/status", "confirm the timed-out desktop operation has stopped")
            if state["attempts"][target] >= state["plan"]["max_attempts"]:
                raise ContractError("retry_limit", "/attempt", "attempt ceiling reached")
            state["attempts"][target] += 1
            path = self._issue(state, target)
            self._save(db, state)
            return path

    def verify(self, run_id):
        with self._connection() as db:
            state = self._state(db, run_id)
            results = {}
            for target in state["attempts"]:
                path = self._job_path(state, target)
                if not path.with_name("result.json").exists():
                    results[target] = {"status": "pending"}
                    continue
                result = validate_receipt(self._issue(state, target))
                results[target] = {"status": result["status"], "attempt_id": result["attempt_id"],
                                   "receipt_sha256": file_sha256(path.with_name("result.json")),
                                   "checks": {name: record["status"] for name, record in result["checks"].items()}}
            ready = all(value["status"] == "ok" for value in results.values())
            fingerprint = _digest({"plan_sha256": state["plan_sha256"], "native": results})
            return {"id": run_id, "plan_sha256": state["plan_sha256"], "mode": state["mode"], "targets": results,
                    "g3": "review_required" if ready and state["mode"] == "staged_review" else (
                        "verified" if ready else "coverage_incomplete"),
                    "verification_fingerprint": fingerprint}

    @staticmethod
    def failure(job_path, code, detail):
        path = Path(job_path)
        job = read_job(path)
        result = {key: job[key] for key in ("target", "attempt_id", "job_digest")}
        result.update(status="failed", host_version=None, readback="not_verified", checks={}, artifacts=[],
                      error_code=code, detail=detail)
        write_once(path.with_name("result.json"), result)
        return result
