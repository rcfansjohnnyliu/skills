"""Versioned command-line entry point for the M1 geometry contract."""
import argparse
import json
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile

from .adapter_bridge import adopt_desktop, prepare_desktop
from .bundles import BundleInput, publish_file
from .capabilities import assess, registry
from .contracts import bundle_digest, load_bundle, parse
from .migrations import migrate_document, project_legacy


def _read(path):
    return parse(path.read_text(encoding="utf-8"))


def _publish(path, data):
    text = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    with NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n", dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
        stream.write(text)
    try:
        publish_file(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def main(argv=None):
    cli = argparse.ArgumentParser(prog="python -m cad_engineering_agent.v03")
    commands = cli.add_subparsers(dest="command", required=True)
    validate = commands.add_parser("validate")
    validate.add_argument("manifest", type=Path)
    validate.add_argument("--dependency", type=Path, action="append", default=[])
    for command in ("migrate", "project"):
        child = commands.add_parser(command)
        child.add_argument("input", type=Path)
        child.add_argument("output", type=Path)
    commands.choices["migrate"].add_argument("--expected-sha256")
    capabilities = commands.add_parser("capabilities")
    capabilities.add_argument("target", nargs="?", default="both", choices=("both", "fusion", "solidworks"))
    capabilities.add_argument("operation", nargs="*")
    capabilities.add_argument("--level", choices=("theory", "adapter", "desktop"), default="desktop")
    for command in ("prepare-desktop", "adopt-desktop"):
        child = commands.add_parser(command)
        child.add_argument("revision", type=Path)
        child.add_argument("workspace", type=Path)
    commands.choices["prepare-desktop"].add_argument("--target", choices=("both", "fusion", "solidworks"), default="both")
    adopt = commands.choices["adopt-desktop"]
    adopt.add_argument("run_id")
    adopt.add_argument("filename", type=Path)
    args = cli.parse_args(argv)
    try:
        if args.command == "validate":
            dependencies = {}
            for path in args.dependency:
                source = _read(path)
                dependencies[bundle_digest(source)] = BundleInput(source, path.parent)
            data = load_bundle(args.manifest, dependencies=dependencies)
            result = {"valid": True, "bundle_sha256": bundle_digest(data), "kind": data["kind"]}
        elif args.command in ("migrate", "project"):
            data = _read(args.input)
            result = (migrate_document(data, root=args.input.parent, expected_sha256=args.expected_sha256)
                      if args.command == "migrate"
                      else project_legacy(data))
            if result.get("assets") and args.input.parent.resolve() != args.output.parent.resolve():
                raise ValueError("publish the new manifest beside its relative assets")
            _publish(args.output, result)
            result = {"output": str(args.output)}
        elif args.command == "capabilities":
            if args.operation:
                result = assess(args.target, args.operation, level=args.level)
            else:
                hosts = registry()
                result = hosts if args.target == "both" else {args.target: hosts[args.target]}
        elif args.command == "prepare-desktop":
            result = prepare_desktop(_read(args.revision), args.workspace, args.target)
        else:
            if args.filename.name != str(args.filename):
                raise ValueError("filename must be a basename within the desktop workspace")
            result = adopt_desktop(_read(args.revision), args.workspace, args.run_id)
            _publish(args.workspace / args.filename, result)
            result = {"output": str(args.workspace / args.filename), "bundle_sha256": result["bundle_sha256"]}
    except (OSError, ValueError) as error:
        print(str(error), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result.get("supported", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())
