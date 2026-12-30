"""Right-handed SE(3) transforms and explicit metric unit conversion."""
from dataclasses import dataclass
from math import fsum, isfinite

from .errors import ContractError


EPSILON = 1e-8
IDENTITY = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
ZERO = (0, 0, 0)
_UNITS = {
    "mm": ("length", 1.0), "cm": ("length", 10.0),
    "m": ("length", 1000.0), "in": ("length", 25.4),
    "rad": ("angle", 1.0), "deg": ("angle", 0.017453292519943295),
    "mm2": ("area", 1.0), "mm3": ("volume", 1.0),
    "px": ("pixel", 1.0), "relative": ("relative", 1.0), "1": ("ratio", 1.0),
}


def quantity_kind(unit: str) -> str:
    if unit not in _UNITS:
        raise ContractError("unknown_unit", "/", f"unregistered unit {unit!r}")
    return _UNITS[unit][0]


def convert(value: float, source_unit: str, target_unit: str) -> float:
    if quantity_kind(source_unit) != quantity_kind(target_unit):
        raise ContractError("incompatible_unit", "/", f"{source_unit} cannot convert to {target_unit}")
    if not _finite(value):
        raise ContractError("invalid_number", "/", "quantity must be a finite number")
    result = value * (_UNITS[source_unit][1] / _UNITS[target_unit][1])
    if not _finite(result):
        raise ContractError("invalid_number", "/", "converted quantity overflowed")
    return result


def _finite(value):
    try:
        return type(value) in (int, float) and isfinite(value)
    except OverflowError:
        return False


def _vector(values):
    if not isinstance(values, (tuple, list)) or len(values) != 3 or not all(map(_finite, values)):
        raise ContractError("invalid_transform", "/", "expected a finite three-vector")
    return tuple(values)


def _dot(first, second):
    try:
        return fsum(a * b for a, b in zip(first, second, strict=True))
    except (OverflowError, ValueError) as exc:
        raise ContractError("invalid_transform", "/", "coordinate computation overflowed") from exc


def _det(matrix):
    a, b, c = matrix
    return a[0]*(b[1]*c[2]-b[2]*c[1]) - a[1]*(b[0]*c[2]-b[2]*c[0]) + a[2]*(b[0]*c[1]-b[1]*c[0])


@dataclass(frozen=True)
class Transform:
    """Maps points from the child frame to the parent frame."""

    rotation: tuple = IDENTITY
    translation: tuple = ZERO

    def __post_init__(self):
        if not isinstance(self.rotation, (list, tuple)) or len(self.rotation) != 3:
            raise ContractError("invalid_transform", "/", "rotation must be 3 x 3")
        rows = tuple(_vector(row) for row in self.rotation)
        if any(abs(item) > 1 + EPSILON for row in rows for item in row):
            raise ContractError("invalid_transform", "/", "rotation component is out of range")
        if (abs(_det(rows) - 1) > EPSILON or
            any(abs(_dot(a, b) - int(i == j)) > EPSILON
                for i, a in enumerate(rows) for j, b in enumerate(rows))):
            raise ContractError("invalid_transform", "/", "rotation must be orthogonal and right-handed")
        object.__setattr__(self, "rotation", rows)
        object.__setattr__(self, "translation", _vector(self.translation))

    def direction(self, direction):
        vector = _vector(direction)
        return _vector(tuple(_dot(row, vector) for row in self.rotation))

    def apply(self, point):
        return _vector(tuple(a + b for a, b in zip(self.direction(point), self.translation, strict=True)))

    def inverse(self):
        inverse_rotation = tuple(zip(*self.rotation, strict=True))
        return Transform(inverse_rotation, tuple(-_dot(row, self.translation) for row in inverse_rotation))

    def compose(self, child: "Transform") -> "Transform":
        columns = tuple(zip(*child.rotation, strict=True))
        rotation = tuple(tuple(_dot(row, col) for col in columns) for row in self.rotation)
        return Transform(rotation, self.apply(child.translation))


class FrameGraph:
    """Transforms are resolved at construction and never span uncalibrated roots."""

    def __init__(self, frames: dict):
        # Each value is (parent_key or None, scale state, child-to-parent transform).
        self._roots = {}
        self._to_root = {}
        self._scales = {}
        for key in frames:
            chain = []
            seen = set()
            node = key
            while node is not None and node not in self._roots:
                if node in seen:
                    raise ContractError("frame_cycle", "/records", f"cycle through {node}")
                if node not in frames:
                    raise ContractError("unresolved_reference", "/records", f"frame {node} is missing")
                seen.add(node)
                chain.append(node)
                node = frames[node][0]
            for current in reversed(chain):
                parent, scale, transform = frames[current]
                self._scales[current] = scale
                if parent is None:
                    if transform != Transform():
                        raise ContractError("invalid_frame_root", "/records", f"root {current} must be identity")
                    self._roots[current] = current
                    self._to_root[current] = transform
                else:
                    if scale != self._scales[parent]:
                        raise ContractError("incompatible_scale", "/records", f"frame {current} changed scale on a rigid edge")
                    self._roots[current] = self._roots[parent]
                    self._to_root[current] = self._to_root[parent].compose(transform)

    def to_global(self, frame, *, metric=False):
        if frame not in self._to_root:
            raise ContractError("unresolved_reference", "/records", f"frame {frame} is missing")
        if metric and self._scales[frame] != "metric":
            raise ContractError("missing_scale", "/records", "relative coordinates have no metric calibration")
        return self._to_root[frame]

    def between(self, source, target, *, metric=False):
        first = self.to_global(source, metric=metric)
        second = self.to_global(target, metric=metric)
        if self._roots[source] != self._roots[target]:
            raise ContractError("disconnected_frames", "/records", "no transform connects the two coordinate roots")
        return second.inverse().compose(first)
