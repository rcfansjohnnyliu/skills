"""Offline JSON Schema registry and semantic validation for MDS 0.3.0."""
from datetime import datetime
from functools import lru_cache
from hashlib import sha256
from importlib.resources import files
import json
from pathlib import Path
import re

from jsonschema import Draft202012Validator, FormatChecker
from jsonschema.exceptions import best_match
import rfc8785

from . import SCHEMA_VERSION
from .bundles import BundleInput, Index, ReferenceContext, asset_file
from .errors import ContractError


@lru_cache(maxsize=1)
def _validator():
    source = files(__package__).joinpath("schemas", "mds-0.3.0.schema.json")
    schema = json.loads(source.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    formats = FormatChecker()

    @formats.checks("date-time", raises=ValueError)
    def utc_timestamp(value):
        if not isinstance(value, str):
            return True
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?Z", value, re.ASCII):
            return False
        datetime.fromisoformat(value)
        return True

    return Draft202012Validator(schema, format_checker=formats)


def _unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ContractError("duplicate_key", "/", key)
        result[key] = value
    return result


def _bad_constant(token):
    raise ContractError("invalid_number", "/", token)


def parse(text: str) -> dict:
    try:
        result = json.loads(text.removeprefix("\ufeff"), object_pairs_hook=_unique_pairs, parse_constant=_bad_constant)
    except (json.JSONDecodeError, ValueError) as exc:
        if isinstance(exc, ContractError):
            raise
        raise ContractError("invalid_json", "/", str(exc)) from exc
    if not isinstance(result, dict):
        raise ContractError("invalid_json", "/", "bundle must be an object")
    return result


def canonical_bytes(value) -> bytes:
    try:
        return rfc8785.dumps(value)
    except (rfc8785.CanonicalizationError, TypeError, OverflowError) as exc:
        raise ContractError("not_canonicalizable", "/", str(exc)) from exc


def bundle_digest(document: dict) -> str:
    return sha256(canonical_bytes({k: v for k, v in document.items() if k != "bundle_sha256"})).hexdigest()


def validate_structure(document: dict) -> dict:
    if not isinstance(document, dict) or document.get("schema_version") != SCHEMA_VERSION:
        raise ContractError("unsupported_schema_version", "/schema_version",
                            "M1 accepts 0.3.0 here; use explicit migration for legacy data")
    error = best_match(_validator().iter_errors(document))
    if error:
        where = "/" + "/".join(str(p).replace("~", "~0").replace("/", "~1") for p in error.absolute_path)
        raise ContractError("schema_error", where, error.message)
    canonical_bytes(document)
    return document


def build_context(document: dict, root: Path | None = None, dependencies: dict[str, BundleInput] | None = None):
    """Visit the closure of supplied dependencies using an offline exact digest registry."""
    sources = dependencies or {}
    indexes = {}
    visiting = set()

    def visit(source, required=None):
        doc = validate_structure(source.document)
        key = bundle_digest(doc)
        if (required is not None and required != key) or doc.get("bundle_sha256", key) != key:
            raise ContractError("digest_mismatch", "/bundle_sha256", key)
        if key in visiting:
            raise ContractError("dependency_cycle", "/dependencies", key)
        if key in indexes:
            return key
        visiting.add(key)
        for dependency in doc["dependencies"]:
            if dependency not in sources:
                raise ContractError("missing_dependency", "/dependencies", dependency)
            visit(sources[dependency], dependency)
        index = Index(key, source)
        for asset in index.assets.values():
            asset_file(index.root, asset)
        indexes[key] = index
        visiting.remove(key)
        return key

    key = visit(BundleInput(document, root))
    return ReferenceContext(key, indexes)


def validate_bundle(document: dict, *, root: Path | None = None, dependencies=None) -> dict:
    from .validation import validate_context

    context = build_context(document, root, dependencies)
    validate_context(context)
    return document


def load_bundle(path: Path, *, dependencies=None) -> dict:
    path = Path(path)
    return validate_bundle(parse(path.read_text(encoding="utf-8")), root=path.parent, dependencies=dependencies)
