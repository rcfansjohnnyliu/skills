"""One M2 command for standalone modules, candidate integration and CAD plans."""
import argparse
import json
from pathlib import Path
import sys

from ..bundles import BundleInput
from ..contracts import bundle_digest, parse, validate_bundle
from ..errors import ContractError
from .capabilities import capability_report
from .comparison import compare_native
from .join import join_candidates
from .module import MODULES, request_document, run_module, validate_result, write_once
from .native import HOSTS, NativeQueue


def _read(path):
    return parse(path.read_text(encoding="utf-8"))


def _dependencies(paths):
    return {bundle_digest(document): BundleInput(document, path.parent) for path in paths if (document := _read(path))}


def _parser():
    parser = argparse.ArgumentParser(prog="python -m cad_engineering_agent.v03.m2")
    commands = parser.add_subparsers(dest="command", required=True)
    new = commands.add_parser("request")
    new.add_argument("module", choices=MODULES)
    new.add_argument("scope")
    new.add_argument("output", type=Path)
    new.add_argument("--asset", type=Path, action="append", default=[])
    new.add_argument("--options", type=Path)
    new.add_argument("--budget", type=Path)
    new.add_argument("--network", action="store_true")
    run = commands.add_parser("run")
    run.add_argument("request", type=Path)
    run.add_argument("output", type=Path)
    compare = commands.add_parser("join")
    compare.add_argument("output", type=Path)
    compare.add_argument("manifests", nargs=3, type=Path)
    validate = commands.add_parser("validate")
    validate.add_argument("manifest", type=Path)
    for command in (run, compare, validate):
        command.add_argument("--dependency", type=Path, action="append", default=[])
    cap = commands.add_parser("capabilities")
    cap.add_argument("--job", type=Path, action="append", default=[])
    host = commands.add_parser("native")
    host.add_argument("workspace", type=Path)
    operations = host.add_subparsers(dest="action", required=True)
    prepare = operations.add_parser("prepare")
    prepare.add_argument("mesh", type=Path)
    prepare.add_argument("geometry", type=Path)
    prepare.add_argument("--target", choices=(*HOSTS, "both"), default="both")
    prepare.add_argument("--mode", choices=("hybrid", "staged_review"), default="hybrid")
    prepare.add_argument("--requires-review", action="store_true")
    prepare.add_argument("--max-attempts", type=int, default=2)
    for action in ("status", "mode", "approve", "issue", "collect", "retry", "run-solidworks", "verify", "compare"):
        child = operations.add_parser(action)
        child.add_argument("run_id")
        if action in ("collect", "issue", "retry"):
            child.add_argument("host", choices=HOSTS)
            if action == "retry":
                child.add_argument("--host-confirmed-idle", action="store_true")
        elif action == "mode":
            child.add_argument("mode", choices=("hybrid", "staged_review"))
        elif action == "approve":
            child.add_argument("fingerprint")
            child.add_argument("--actor", required=True)
        elif action == "compare":
            child.add_argument("--report", type=Path)
    return parser


def _native(args):
    queue = NativeQueue(args.workspace)
    if args.action == "prepare":
        geometry = _read(args.geometry)
        if set(geometry) != {"solid", "surface"}:
            raise ContractError("invalid_plan", "/geometry", "expected solid and surface")
        targets = HOSTS if args.target == "both" else (args.target,)
        run_id = queue.prepare(args.mesh, geometry["solid"], geometry["surface"], targets=targets,
                               mode=args.mode, requires_review=args.requires_review, max_attempts=args.max_attempts)
        return queue.status(run_id)
    if args.action == "status":
        return queue.status(args.run_id)
    if args.action == "verify":
        return queue.verify(args.run_id)
    if args.action == "compare":
        result = compare_native(queue, args.run_id)
        if args.report:
            write_once(args.report, result)
        return result
    if args.action == "mode":
        return queue.mode(args.run_id, args.mode)
    if args.action == "approve":
        return queue.approve(args.run_id, args.fingerprint, actor=args.actor)
    if args.action == "collect":
        return queue.collect(args.run_id, args.host)
    if args.action == "issue":
        return {"job": str(queue.issue(args.run_id, args.host))}
    if args.action == "retry":
        return {"job": str(queue.retry(args.run_id, args.host, host_confirmed_idle=args.host_confirmed_idle))}
    from ..hosts.solidworks_m2 import run_job
    return run_job(queue.issue(args.run_id, "solidworks"))


def _dispatch(args):
    if args.command == "request":
        return request_document(args.module, args.scope, args.asset, args.output.parent,
                                options=_read(args.options) if args.options else None, network=args.network,
                                budgets=_read(args.budget) if args.budget else None)
    if args.command == "run":
        result = run_module(args.request, args.output, dependencies=_dependencies(args.dependency))
        return {"status": result["status"], "module": result["module"], "bundle_sha256": result["bundle_sha256"],
                "manifest": str(args.output / "manifest.json"), "diagnostics": result["diagnostics"]}
    if args.command == "validate":
        document = _read(args.manifest)
        validator = validate_result if document.get("kind") == "module_result" else validate_bundle
        validator(document, root=args.manifest.parent, dependencies=_dependencies(args.dependency))
        return {"valid": True, "kind": document["kind"], "bundle_sha256": bundle_digest(document)}
    if args.command == "join":
        return join_candidates(args.manifests, args.output, dependencies=_dependencies(args.dependency))
    if args.command == "capabilities":
        return capability_report(args.job)
    return _native(args)


def main(argv=None):
    args = _parser().parse_args(argv)
    try:
        result = _dispatch(args)
        if args.command == "request":
            write_once(args.output, result)
            result = {"request": str(args.output), "module": result["module"]}
    except (OSError, ValueError, RuntimeError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 1 if result.get("status") in ("blocked", "failed") else 0


if __name__ == "__main__":
    raise SystemExit(main())
