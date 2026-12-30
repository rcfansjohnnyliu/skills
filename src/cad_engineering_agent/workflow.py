"""Persist and advance one main agent's staged CAD workflow."""

import hashlib
import json
import sqlite3
import tomllib
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from .cad_geometry import compare_cad_geometry
from .geometry import verify_geometry
from .mds import digest as mds_digest, validate
from .native import check_native


PROFILE = tomllib.loads(Path(__file__).with_name("agent.toml").read_text(encoding="utf-8"))
MODES = ("hybrid", "staged_review")
TARGETS = {"both": ("fusion", "solidworks"), "fusion": ("fusion",),
           "solidworks": ("solidworks",), "geometry": ()}


def _serialize(data: object) -> str:
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _stamp(data: object) -> str:
    return hashlib.sha256(_serialize(data).encode()).hexdigest()


def _event(state: dict, kind: str, **details: object) -> None:
    state["events"].append({"at": datetime.now(timezone.utc).isoformat(), "type": kind, **details})


def _route(intent: str, model: dict, targets: tuple, *, prototype: bool = False) -> list[str]:
    stages = ["intake"]
    assembly = bool(model["occurrences"])
    if intent == "reverse":
        stages.append("reverse")
    if prototype or (assembly and intent == "design"):
        stages.append("mechanical")
    # A new assembly drives its parts. Reconstruction starts from observed parts.
    if assembly and intent == "design":
        stages.append("assembly")
    stages.append("part")
    if assembly and intent == "reverse":
        stages.append("assembly")
    stages.extend((*targets, "verification"))
    if len(targets) == 2:
        stages.append("cad_comparison")
    stages.append("review")
    return [PROFILE["skills"][stage] for stage in stages]


class Workflow:
    def __init__(self, workspace: Path):
        self.workspace = workspace.resolve()
        self.workspace.mkdir(parents=True, exist_ok=True)
        self.database = self.workspace / "runs.sqlite3"
        with self._connect() as db:
            db.execute("CREATE TABLE IF NOT EXISTS runs (id TEXT PRIMARY KEY, state TEXT NOT NULL)")

    @contextmanager
    def _connect(self):
        db = sqlite3.connect(self.database, timeout=30)
        try:
            with db:
                yield db
        finally:
            db.close()

    @staticmethod
    def _read(db: sqlite3.Connection, run_id: str) -> dict:
        entry = db.execute("SELECT state FROM runs WHERE id = ?", (run_id,)).fetchone()
        if entry is None:
            raise ValueError(f"Unknown run: {run_id}")
        return json.loads(entry[0])

    @contextmanager
    def _edit(self, run_id: str):
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            state = self._read(db, run_id)
            yield state
            db.execute("UPDATE runs SET state = ? WHERE id = ?", (_serialize(state), run_id))

    def status(self, run_id: str) -> dict:
        with self._connect() as db:
            return self._read(db, run_id)

    def start(self, model: dict, *, intent: str = "design", mode: str | None = None,
              target: str | None = None, revision: dict | None = None, export_surface: bool = False,
              prototype_brief: str | None = None) -> dict:
        mode = mode or PROFILE["agent"]["default_mode"]
        target = target or PROFILE["agent"]["default_target"]
        if mode not in MODES or target not in TARGETS or intent not in ("design", "reverse"):
            raise ValueError("Unknown execution mode, target or task intent")
        model = validate(model)
        if export_surface and (len(model["parts"]) != 1 or model["occurrences"] or target == "geometry" or revision):
            raise ValueError("Native surface export requires an initial build of one standalone part")
        if intent == "reverse" and not model["evidence"]:
            raise ValueError("Reverse engineering needs at least one evidence record")
        state = {
            "id": uuid4().hex, "status": "new", "phase": "G1", "mode": mode,
            "target": target, "intent": intent,
            "skills": _route(intent, model, TARGETS[target], prototype=prototype_brief is not None),
            "mds": model, "mds_sha256": mds_digest(model), "events": [], "approvals": {},
            "pending_gate": None, "geometry": None,
            "native": {name: {"attempt": 1, "status": "pending", "verification": None}
                       for name in TARGETS[target]},
        }
        if prototype_brief is not None:
            if not isinstance(prototype_brief, str) or not prototype_brief.strip() or "\x00" in prototype_brief:
                raise ValueError("Provide a non-empty UTF-8 prototype brief")
            # Keep requirements in the review record, outside the CAD payload and MDS.
            state["prototype"] = {
                "brief": prototype_brief,
                "motion_clearance": "not_assessed", "drawing_compliance": "not_assessed",
                "physical_test": "not_assessed", "production_readiness": "not_assessed",
            }
        _event(state, "started", mode=mode, target=target)
        if revision is not None:
            state["revision"] = revision
            _event(state, "native_revision", base_run_id=revision["base_run_id"])
        if export_surface:
            state["export_surface"] = True
        self._advance(state)
        with self._connect() as db:
            db.execute("INSERT INTO runs VALUES (?, ?)", (state["id"], _serialize(state)))
        return state

    def revise_height(self, run_id: str, model: dict, *, mode: str | None = None) -> dict:
        """Issue a new run that edits the original native extrusion on each host."""
        original = self.status(run_id)
        self.verify(run_id, require_native=True)
        base = original["mds"]
        model = validate(model)
        if (len(base["parts"]) != 1 or base["occurrences"] or
            {"axial_features", "edge_finish"} & base["parts"][0].keys()):
            raise ValueError("Native height revisions require one standalone simple extrusion")
        if len(model["parts"]) != 1:
            raise ValueError("A height revision must keep the original part")
        revised_part = model["parts"][0]
        height = revised_part["height"]
        old = base["parts"][0]["height"]
        if height == old or {**model, "parts": [{**revised_part, "height": old}]} != base:
            raise ValueError("Only the original MDS part height may change in this revision")
        sources = {}
        for target, entry in original["native"].items():
            artifacts = entry["verification"]["artifacts"]
            if len(artifacts) != 1:
                raise ValueError("Native revision requires one verified part artifact per CAD")
            name, sha = next(iter(artifacts.items()))
            sources[target] = {"path": str(self._directory(original, target) / name), "sha256": sha,
                               "before_height_mm": old}
        return self.start(model, intent=original["intent"], target=original["target"],
                          mode=mode or original["mode"], revision={"base_run_id": run_id, "sources": sources},
                          prototype_brief=original.get("prototype", {}).get("brief"))

    def advance(self, run_id: str) -> dict:
        with self._edit(run_id) as state:
            self._advance(state)
        return state

    def switch_mode(self, run_id: str, mode: str) -> dict:
        if mode not in MODES:
            raise ValueError(f"Unknown execution mode: {mode}")
        with self._edit(run_id) as state:
            if state["status"] == "complete":
                raise ValueError("Completed runs are sealed")
            if state["mode"] != mode:
                _event(state, "mode_changed", previous=state["mode"], mode=mode)
                state["mode"] = mode
            self._advance(state)
        return state

    def approve(self, run_id: str, gate: str, fingerprint: str, actor: str) -> dict:
        if not actor.strip():
            raise ValueError("An approver name is required")
        with self._edit(run_id) as state:
            pending = state["pending_gate"]
            if not pending or (gate, fingerprint) != (pending["gate"], pending["fingerprint"]):
                raise ValueError("Approval must match the current pending gate and fingerprint")
            if gate == "G3":
                if self._invalidate_native(state):
                    return state
            state["approvals"][gate] = fingerprint
            _event(state, "approved", gate=gate, fingerprint=fingerprint, actor=actor)
            self._advance(state)
        return state

    def _gate(self, state: dict, payload: object, *, force_review: bool = False) -> bool:
        gate = state["phase"]
        fingerprint = _stamp({
            "id": state["id"], "gate": gate, "mds_sha256": state["mds_sha256"], "intent": state["intent"],
            "target": state["target"], "payload": payload,
        })
        if state["approvals"].get(gate) == fingerprint:
            state["pending_gate"] = None
            return True
        if force_review or state["mode"] == "staged_review":
            state["status"] = "waiting_review"
            state["pending_gate"] = {"gate": gate, "fingerprint": fingerprint}
            if force_review:
                state["pending_gate"]["reason"] = "Estimated evidence requires explicit approval"
            return False
        state["pending_gate"] = None
        _event(state, "auto_passed", gate=gate, fingerprint=fingerprint, actor="hybrid/0.1")
        return True

    def _advance(self, state: dict) -> None:
        if state["phase"] == "G1":
            evidence = state["mds"]["evidence"]
            estimated = any(item["status"] == "estimated" for item in evidence)
            scope = {"evidence": evidence, "prototype": state["prototype"]} if "prototype" in state else evidence
            if not self._gate(state, scope, force_review=estimated):
                return
            state["phase"] = "G2"
        if state["phase"] == "G2":
            geometry = verify_geometry(state["mds"])
            state["geometry"] = geometry
            if not geometry["passed"]:
                state.update(status="blocked_geometry", pending_gate=None)
                return
            if not self._gate(state, geometry):
                return
            state["phase"] = "native"
        if state["phase"] == "native":
            statuses = {entry["status"] for entry in state["native"].values()}
            if "failed" in statuses:
                state["status"] = "native_failed"
            elif "pending" in statuses:
                state["status"] = "awaiting_native"
            else:
                state["phase"] = "G3"
        if state["phase"] == "G3":
            if self._invalidate_native(state):
                return
            if self._gate(state, self.report(state)):
                state.update(status="complete", phase="done")
                _event(state, "completed")

    def _directory(self, state: dict, target: str) -> Path:
        attempt = state["native"][target]["attempt"]
        return self.workspace / state["id"] / target / f"attempt-{attempt}"

    @staticmethod
    def _identity(state: dict, target: str) -> dict:
        attempt = state["native"][target]["attempt"]
        return {"target": target, "mds_sha256": state["mds_sha256"],
                "attempt_id": f"{state['id']}:{target}:{attempt}"}

    def _job_payload(self, state: dict, target: str) -> str:
        payload = {"schema_version": "0.1", "mds": state["mds"], **self._identity(state, target)}
        if "revision" in state:
            payload["revision"] = state["revision"]["sources"][target]
        if state.get("export_surface"):
            payload["export_surface"] = True
        return _serialize(payload)

    def _inspect(self, state: dict, target: str, *, detailed: bool = False) -> dict:
        directory = self._directory(state, target)
        try:
            if (directory / "job.json").read_text(encoding="utf-8") != self._job_payload(state, target):
                raise ValueError("CAD job differs from the issued job")
        except (OSError, ValueError) as exc:
            return {"passed": False, "target": target, "errors": [str(exc)]}
        return check_native(directory, self._identity(state, target), state["geometry"], detailed=detailed,
                            revision=state.get("revision", {}).get("sources", {}).get(target),
                            export_surface=state.get("export_surface", False))

    def job(self, run_id: str, target: str) -> Path:
        with self._edit(run_id) as state:
            entry = state["native"].get(target)
            if state["phase"] != "native" or entry is None or entry["status"] != "pending":
                raise ValueError("CAD job requires a cleared G2 and a pending target")
            directory = self._directory(state, target)
            directory.mkdir(parents=True, exist_ok=True)
            job = directory / "job.json"
            payload = self._job_payload(state, target)
            if job.exists():
                if job.read_text(encoding="utf-8") != payload:
                    raise ValueError(f"Existing CAD job differs from the issued job: {job}")
            else:
                temporary = directory / f"job-{uuid4().hex}.tmp"
                temporary.write_text(payload, encoding="utf-8")
                temporary.replace(job)
                _event(state, "job_issued", target=target, attempt=entry["attempt"])
        return job

    def collect(self, run_id: str, target: str) -> dict:
        with self._edit(run_id) as state:
            entry = state["native"].get(target)
            if state["phase"] != "native" or entry is None or entry["status"] != "pending":
                raise ValueError("Collection requires a pending CAD target")
            directory = self._directory(state, target)
            if not (directory / "job.json").is_file() or not (directory / "result.json").is_file():
                raise ValueError("CAD job or result.json is missing. Wait for the host to finish.")
            result = self._inspect(state, target)
            entry.update(status="passed" if result["passed"] else "failed", verification=result)
            _event(state, "native_collected", target=target, attempt=entry["attempt"], passed=result["passed"])
            self._advance(state)
        return state

    def retry(self, run_id: str, target: str, *, abandoned: bool = False) -> dict:
        with self._edit(run_id) as state:
            entry = state["native"].get(target)
            if entry is None or state["phase"] not in ("native", "G3"):
                raise ValueError("No retryable CAD target")
            if entry["status"] == "pending" and not abandoned:
                raise ValueError("Collect the result first, or use --abandoned after the host stops")
            if entry["status"] == "passed" and state["phase"] != "G3":
                raise ValueError("Target already passed")
            _event(state, "native_retry", target=target, previous_attempt=entry["attempt"],
                   previous_verification=entry["verification"], abandoned=abandoned)
            entry.update(attempt=entry["attempt"] + 1, status="pending", verification=None)
            state.update(phase="native", pending_gate=None)
            state["approvals"].pop("G3", None)
            self._advance(state)
        return state

    def _check_integrity(self, state: dict) -> None:
        changed = self._changed_native(state)
        if changed:
            raise ValueError(f"CAD artifacts changed or are missing for: {', '.join(changed)}")

    def _changed_native(self, state: dict) -> list[str]:
        return [target for target, entry in state["native"].items()
                if self._inspect(state, target) != entry["verification"]]

    def _invalidate_native(self, state: dict) -> bool:
        changed = self._changed_native(state)
        if not changed:
            return False
        for target in changed:
            state["native"][target]["status"] = "failed"
            _event(state, "native_invalidated", target=target, reason="Artifacts changed or are missing")
        state.update(phase="native", status="native_failed", pending_gate=None)
        return True

    def report(self, state: dict) -> dict:
        report = {
            "id": state["id"], "mds_sha256": state["mds_sha256"], "target": state["target"],
            "geometry": state["geometry"],
            "native": {target: {**entry, "directory": str(self._directory(state, target))}
                       for target, entry in state["native"].items()},
        }
        if "prototype" in state:
            report["prototype"] = state["prototype"]
        return report

    def verify(self, run_id: str, *, require_native: bool = False) -> dict:
        state = self.status(run_id)
        if state["status"] != "complete":
            raise ValueError(f"Run is {state['status']}; delivery has not cleared G3")
        if require_native and not state["native"]:
            raise ValueError("Run has geometry-only coverage")
        self._check_integrity(state)
        return {**self.report(state), "passed": True}

    def compare(self, run_id: str) -> dict:
        state = self.status(run_id)
        if state["target"] != "both" or not state["geometry"] or not state["geometry"]["passed"]:
            raise ValueError("Geometry comparison requires a validated run targeting both CAD systems")
        readings = {}
        for target, entry in state["native"].items():
            directory = self._directory(state, target)
            if entry["status"] == "pending" and not (directory / "result.json").is_file():
                continue
            reading = self._inspect(state, target, detailed=True)
            sealed = entry["verification"]
            result_digest = reading.get("result_sha256")
            if sealed and sealed.get("result_sha256") and result_digest and sealed["result_sha256"] != result_digest:
                reading["passed"] = False
                reading["errors"].append("Native result changed after collection")
            readings[target] = reading
        report = compare_cad_geometry(state["mds"], state["geometry"], readings)
        return {"run_id": run_id, "mds_sha256": state["mds_sha256"], "workflow_status": state["status"], **report}
