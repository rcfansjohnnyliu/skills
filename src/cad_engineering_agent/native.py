"""Check native evidence against independent MDS expectations."""

import hashlib
import json
import math
from pathlib import Path, PurePosixPath


def file_sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _reject_constant(token: str):
    raise ValueError(f"Invalid native result number: {token}")


def check_native(directory: Path, identity: dict, geometry: dict, *, detailed: bool = False,
                 revision: dict | None = None, export_surface: bool = False) -> dict:
    """Read a host attempt and verify its files, bodies and component placements."""
    target = identity["target"]
    result_file = directory / "result.json"
    try:
        payload = result_file.read_bytes()
        report = json.loads(payload, parse_constant=_reject_constant, parse_float=lambda token: _number(float(token)))
        if not isinstance(report, dict) or any(report.get(key) != value for key, value in identity.items()):
            raise ValueError("Result target, attempt or MDS hash differs from the issued job")
        if "error" in report:
            raise ValueError(f"CAD host error: {report['error']}")
        if not isinstance(report.get("host_version"), str) or not report["host_version"].strip():
            raise ValueError("Result requires a CAD host version")
        artifacts = _artifacts(directory, target, report["artifacts"], geometry)
        if report.get("artifact_sha256") != artifacts:
            raise ValueError("Native files differ from the hashes captured by the CAD host")
        errors = _compare(report, geometry)
        verification = {
            "passed": not errors, "errors": errors, "target": target,
            "host_version": report["host_version"], "result_sha256": hashlib.sha256(payload).hexdigest(),
            "artifacts": artifacts, "parts": report["parts"], "occurrences": report["occurrences"],
        }
        if detailed:
            verification.update(measurement_version=report.get("measurement_version"), readback=report.get("readback"))
        if revision:
            evidence = report.get("parameter_update")
            if not isinstance(evidence, dict) or evidence.get("source_sha256") != revision["sha256"]:
                raise ValueError("Native report is missing the expected parameter-update lineage")
            expected_height = next(iter(geometry["parts"].values()))["bounds_mm"][5]
            if (not math.isclose(_number(evidence.get("before_height_mm")), revision["before_height_mm"], abs_tol=1e-4)
                or not math.isclose(_number(evidence.get("after_height_mm")), expected_height, abs_tol=1e-4)
                or not evidence.get("feature")):
                raise ValueError("Reopened native parametric height or feature identity differs")
            verification["parameter_update"] = evidence
        if export_surface:
            mesh = directory / "mesh.stl"
            if (not mesh.is_file() or mesh.is_symlink() or not mesh.stat().st_size
                or file_sha256(mesh) != report.get("surface_sha256")):
                raise ValueError("Native STL export is missing or its digest differs")
            verification["surface_sha256"] = report["surface_sha256"]
        return verification
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return {"passed": False, "target": target, "errors": [str(exc)]}


def _artifacts(directory: Path, target: str, values: list, geometry: dict) -> dict:
    if not isinstance(values, list) or not values:
        raise ValueError("Result must list native artifact files")
    files = {}
    for name in values:
        if not isinstance(name, str):
            raise ValueError("Artifact paths must be strings")
        name = name.replace("\\", "/")
        relative = PurePosixPath(name)
        if ":" in name or relative.is_absolute() or ".." in relative.parts or not relative.parts:
            raise ValueError(f"Unsafe artifact path: {name}")
        path = directory.joinpath(*relative.parts).resolve(strict=True)
        if not path.is_relative_to(directory.resolve()) or not path.is_file() or not path.stat().st_size:
            raise ValueError(f"Missing, empty or external artifact: {name}")
        key = relative.as_posix()
        if key.casefold() in {item.casefold() for item in files}:
            raise ValueError(f"Duplicate artifact: {name}")
        files[key] = file_sha256(path)
    suffixes = sorted(PurePosixPath(name).suffix.lower() for name in files)
    expected = [".f3d"] if target == "fusion" else (
        [".sldasm"] * bool(geometry["occurrences"]) + [".sldprt"] * len(geometry["parts"])
    )
    if suffixes != expected:
        raise ValueError(f"Unexpected native artifact set: {suffixes}, expected {expected}")
    return files


def _number(value: object) -> float:
    if isinstance(value, bool) or not isinstance(value, (float, int)):
        raise ValueError(f"Expected finite numeric measurement, got {value!r}")
    try:
        if math.isfinite(value):
            return value
    except OverflowError:
        pass
    raise ValueError(f"Expected finite numeric measurement, got {value!r}")


def _compare(report: dict, geometry: dict) -> list[str]:
    errors = []
    linear_tolerance = 1e-4
    for group, vector_key, length in (
        ("parts", "bounds_mm", 6), ("occurrences", "translation_mm", 3),
    ):
        actual, expected = report[group], geometry[group]
        if not isinstance(actual, dict) or actual.keys() != expected.keys():
            raise ValueError(f"Result {group} IDs differ from the MDS")
        for key, reference in expected.items():
            row = actual[key]
            if not isinstance(row, dict):
                raise ValueError(f"Invalid measurement for {group}/{key}")
            vector = row[vector_key]
            if not isinstance(vector, list) or len(vector) != length:
                raise ValueError(f"Invalid {vector_key} for {group}/{key}")
            if any(abs(_number(measurement) - value) > linear_tolerance
                   for measurement, value in zip(vector, reference[vector_key])):
                errors.append(f"{group}/{key}/{vector_key}: got {vector}, expected {reference[vector_key]}")
            if group == "parts":
                volume = _number(row["volume_mm3"])
                if volume <= 0 or not math.isclose(
                    volume, reference["volume_mm3"], rel_tol=1e-6, abs_tol=1e-5,
                ):
                    errors.append(f"parts/{key}/volume_mm3: got {volume}, expected {reference['volume_mm3']}")
            else:
                if row["part"] != reference["part"]:
                    errors.append(f"occurrences/{key}/part: got {row['part']}, expected {reference['part']}")
                angle = _number(row["rotation_deg"])
                if abs(math.remainder(angle - reference["rotation_deg"], 360)) > 1e-4:
                    errors.append(f"occurrences/{key}/rotation_deg: got {angle}, expected {reference['rotation_deg']}")
    return errors
