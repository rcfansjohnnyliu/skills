"""Portable artifact paths, immutable bytes and typed, digest-pinned references."""
from dataclasses import dataclass
from hashlib import file_digest
import os
from pathlib import Path, PurePosixPath
import re

from .errors import ContractError


_WINDOWS_DEVICE = re.compile(r"^(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\.|$)", re.IGNORECASE)


def file_sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def publish_file(temporary: Path, final: Path) -> None:
    """Atomically publish a completed sibling file, failing if the name exists."""
    if os.name == "nt":
        temporary.rename(final)
    else:
        os.link(temporary, final)


def relative_asset_path(value: str) -> PurePosixPath:
    path = PurePosixPath(value)
    if (not path.parts or path.is_absolute() or path.as_posix() != value or
        any(part in (".", "..") or part.endswith((".", " ")) or _WINDOWS_DEVICE.match(part)
            or any(c in "\\:*?<>|\"" or ord(c) < 32 for c in part) for part in path.parts)):
        raise ContractError("unsafe_asset_path", "/assets/relative_path", repr(value))
    return path


def asset_file(root: Path | None, entry: dict) -> Path:
    relative = relative_asset_path(entry["relative_path"])
    if root is None:
        raise ContractError("asset_root_required", "/assets", entry["id"])
    base = Path(root).resolve()
    try:
        candidate = base.joinpath(*relative.parts).resolve(strict=True)
        if not candidate.is_relative_to(base) or not candidate.is_file():
            raise ContractError("unsafe_asset_path", "/assets", entry["id"])
        if candidate.stat().st_size != entry["byte_length"] or file_sha256(candidate) != entry["sha256"]:
            raise ContractError("digest_mismatch", "/assets", entry["id"])
    except OSError as exc:
        raise ContractError("missing_asset", "/assets", entry["id"]) from exc
    return candidate


def pointer(value, path: str):
    """Resolve an RFC 6901 pointer without Python negative indexes or append."""
    if path and not path.startswith("/"):
        raise ContractError("invalid_pointer", "/references", repr(path))
    for token in path.split("/")[1:]:
        if re.search(r"~(?![01])", token):
            raise ContractError("invalid_pointer", "/references", repr(path))
        token = token.replace("~1", "/").replace("~0", "~")
        try:
            if isinstance(value, list) and re.fullmatch(r"(0|[1-9][0-9]*)", token):
                value = value[int(token)]
            elif isinstance(value, dict):
                value = value[token]
            else:
                raise KeyError(token)
        except (KeyError, IndexError, ValueError) as exc:
            raise ContractError("unresolved_pointer", "/references", repr(path)) from exc
    return value


@dataclass(frozen=True)
class BundleInput:
    document: dict
    root: Path | None = None


class Index:
    def __init__(self, key: str, source: BundleInput):
        self.key, self.document, self.root = key, source.document, source.root
        self.assets = {}
        self.nodes = {}
        paths = set()
        for asset in self.document["assets"]:
            folded = relative_asset_path(asset["relative_path"]).as_posix().casefold()
            if asset["id"] in self.assets or folded in paths:
                raise ContractError("duplicate_id", "/assets", asset["id"])
            paths.add(folded)
            self.assets[asset["id"]] = asset
        for record in self.document["records"]:
            self._add(record, record["kind"])
        for group, kind in (("parts", "part"), ("occurrences", "occurrence"), ("parameters", "parameter"),
                            ("features", "feature"), ("evidence_conflicts", "evidence_conflict")):
            for item in self.document.get("model", {}).get(group, ()):
                self._add(item, kind)

    def _add(self, node, kind):
        if node["id"] in self.nodes:
            raise ContractError("duplicate_id", "/records", node["id"])
        self.nodes[node["id"]] = (kind, node)

    def asset(self, ref: dict, role=None):
        key = ref["asset_id"]
        if key not in self.assets:
            raise ContractError("unresolved_reference", "/assets", key)
        asset = self.assets[key]
        if role and asset["role"] not in role:
            raise ContractError("asset_role_mismatch", "/assets", f"{key} is {asset['role']}, expected {role}")
        return asset


class ReferenceContext:
    def __init__(self, primary: str, indexes: dict[str, Index]):
        self.primary = primary
        self.indexes = indexes

    def resolve(self, ref: dict, kinds=None, *, owner: str | None = None, whole=False):
        """Return (bundle digest, id), declared kind, and resolved JSON value."""
        owner = owner or self.primary
        home = self.indexes[owner]
        key = ref.get("bundle_sha256", owner)
        if "bundle_sha256" in ref and key not in home.document["dependencies"]:
            raise ContractError("undeclared_dependency", "/references", key)
        index = self.indexes.get(key)
        if index is None or ref["id"] not in index.nodes:
            raise ContractError("unresolved_reference", "/references", ref["id"])
        kind, node = index.nodes[ref["id"]]
        if kinds and kind not in kinds:
            raise ContractError("reference_kind_mismatch", "/references", f"{ref['id']} is {kind}, expected {kinds}")
        if whole and "pointer" in ref:
            raise ContractError("invalid_pointer", "/references", "a whole entity is required")
        return (key, ref["id"]), kind, pointer(node, ref.get("pointer", ""))
