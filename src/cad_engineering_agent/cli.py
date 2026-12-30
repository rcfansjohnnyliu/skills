"""Command-line entry point for CAD Engineering Agent."""

import argparse
import json
import sqlite3
from pathlib import Path

from . import __version__
from .geometry import verify_geometry
from .intake import compile_prompt
from .mds import load, validate
from .workflow import MODES, PROFILE, TARGETS, Workflow


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="cad-agent", description="Prepare and verify native CAD builds.")
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("--workspace", type=Path, default=Path(".cad-agent"),
                        help="State and artifact directory (default: .cad-agent)")
    commands = parser.add_subparsers(dest="command", required=True)
    validation = commands.add_parser("validate", help="Validate MDS and calculate geometry")
    validation.add_argument("mds", type=Path)
    start = commands.add_parser("start", help="Freeze an MDS and start its review workflow")
    source = start.add_mutually_exclusive_group(required=True)
    source.add_argument("--mds", type=Path)
    source.add_argument("--prompt")
    start.add_argument("--intent", choices=("design", "reverse"), help="Explicit task intent for MDS input")
    start.add_argument("--source", help="Measurement or specification reference for a prompt")
    start.add_argument("--evidence-status", choices=("measured", "nominal", "estimated"))
    start.add_argument("--prototype-brief", type=Path, metavar="FILE",
                       help="Attach a UTF-8 prototype plan to CAD review. Physical tests remain separate.")
    start.add_argument("--mode", choices=MODES)
    start.add_argument("--target", choices=TARGETS)
    start.add_argument("--export-surface", action="store_true", help="Export native STL from a reopened standalone part")
    fusion = commands.add_parser("install-fusion", help="Copy a standalone Fusion UI script to a new folder")
    fusion.add_argument("destination", type=Path, help="Parent folder for the script bundle")
    mesh = commands.add_parser("mesh-to-cad", help="Fit supported extrusions and through-holes to a triangle mesh")
    mesh.add_argument("mesh", type=Path)
    mesh.add_argument("--units", choices=("mm", "cm", "m", "in"), required=True,
                      help="Physical unit of the input mesh coordinates")
    mesh.add_argument("--tolerance-mm", type=float, default=0.1)
    mesh.add_argument("--mds-output", type=Path, help="Save the recognized, estimated MDS to a new file")
    mesh.add_argument("--report", type=Path, help="Save the analysis report to a new file")

    def for_run(name, help_text):
        command = commands.add_parser(name, help=help_text)
        command.add_argument("run_id")
        return command

    for_run("status", "Show the frozen task, review and native job state")
    revision = for_run("revise-height", "Edit the native extrusion depth from a completed standalone run")
    revision.add_argument("--mds", type=Path, required=True)
    revision.add_argument("--mode", choices=MODES)
    for_run("advance", "Re-evaluate the current checkpoint")
    for_run("mode", "Switch modes for subsequent checkpoints").add_argument("mode", choices=MODES)
    approve = for_run("approve", "Approve the current gate fingerprint")
    approve.add_argument("gate", choices=("G1", "G2", "G3"))
    approve.add_argument("fingerprint")
    approve.add_argument("--actor", required=True)
    for_run("job", "Write a native host job").add_argument("target", choices=("fusion", "solidworks"))
    for_run("collect", "Verify and record a host result").add_argument("target", choices=("fusion", "solidworks"))
    retry = for_run("retry", "Issue a fresh attempt directory for a stopped or failed host")
    retry.add_argument("target", choices=("fusion", "solidworks"))
    retry.add_argument("--abandoned", action="store_true")
    solidworks = for_run("run-solidworks", "Build in SolidWorks and collect its result")
    solidworks.add_argument("--part-template", type=Path)
    solidworks.add_argument("--assembly-template", type=Path)
    for_run("verify", "Verify the sealed report and artifact hashes").add_argument(
        "--require-native", action="store_true",
    )
    for_run("compare-cad", "Compare reopened native CAD measurements for the same MDS").add_argument(
        "--report", type=Path, help="Save the comparative report to a new JSON file",
    )
    return parser


def _write_report(path: Path | None, data: dict) -> None:
    if path is not None:
        serialized = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False)
        with path.open("x", encoding="utf-8") as stream:
            stream.write(serialized + "\n")


def _dispatch(args):
    command = args.command
    if command == "validate":
        model = load(args.mds)
        geometry = verify_geometry(model)
        return geometry, 0 if geometry["passed"] else 1
    if command == "install-fusion":
        from .adapters.fusion import install_script

        return {"script_directory": str(install_script(args.destination))}, 0
    if command == "mesh-to-cad":
        from .reconstruction import analyze_mesh

        if args.mds_output and args.report and args.mds_output.resolve() == args.report.resolve():
            raise ValueError("Analysis report and MDS output must have different paths")
        for path in (args.report, args.mds_output):
            if path and path.exists():
                raise FileExistsError(path)
        analysis = analyze_mesh(args.mesh, units=args.units, tolerance_mm=args.tolerance_mm)
        analysis["skill"] = PROFILE["skills"]["mesh_reconstruction"]
        _write_report(args.report, analysis)
        if analysis["recognized"]:
            _write_report(args.mds_output, analysis["mds"])
        return analysis, int(not analysis["recognized"])

    workflow = Workflow(args.workspace)
    if command == "start":
        if args.mds is not None:
            if args.source is not None or args.evidence_status is not None:
                raise ValueError("Use the MDS evidence array with --mds")
            model, intent = load(args.mds), args.intent or "design"
        else:
            if args.intent is not None:
                raise ValueError("With --prompt, include the task intent in the prompt")
            model, intent = compile_prompt(args.prompt, source=args.source, evidence_status=args.evidence_status)
        brief = args.prototype_brief.read_text(encoding="utf-8-sig") if args.prototype_brief else None
        result = workflow.start(model, intent=intent, mode=args.mode, target=args.target,
                                export_surface=args.export_surface, prototype_brief=brief)
        return result, int(result["status"] == "blocked_geometry")

    run_id = args.run_id
    if command == "status":
        return workflow.status(run_id), 0
    if command == "advance":
        result = workflow.advance(run_id)
    elif command == "revise-height":
        result = workflow.revise_height(run_id, load(args.mds), mode=args.mode)
    elif command == "mode":
        result = workflow.switch_mode(run_id, args.mode)
    elif command == "approve":
        result = workflow.approve(run_id, args.gate, args.fingerprint, args.actor)
    elif command == "job":
        return {"job": str(workflow.job(run_id, args.target))}, 0
    elif command == "collect":
        result = workflow.collect(run_id, args.target)
    elif command == "retry":
        result = workflow.retry(run_id, args.target, abandoned=args.abandoned)
    elif command == "run-solidworks":
        from .adapters.solidworks import run_job

        job = workflow.job(run_id, "solidworks")
        run_job(job, part_template=args.part_template, assembly_template=args.assembly_template)
        result = workflow.collect(run_id, "solidworks")
    elif command == "verify":
        return workflow.verify(run_id, require_native=args.require_native), 0
    elif command == "compare-cad":
        result = workflow.compare(run_id)
        _write_report(args.report, result)
        return result, int(not result["passed"])
    else:
        raise ValueError(f"Unknown command: {command}")
    return result, int(result["status"] in ("blocked_geometry", "native_failed"))


def main(argv=None) -> int:
    args = _parser().parse_args(argv)
    try:
        payload, code = _dispatch(args)
    except (OSError, ValueError, RuntimeError, sqlite3.Error) as exc:
        payload, code = {"error": str(exc)}, 1
    print(json.dumps(payload, indent=2, allow_nan=False))
    return code
