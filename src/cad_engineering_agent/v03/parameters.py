"""Dependency order and dimensionally checked parameter evaluation."""
import heapq
import math

from .errors import ContractError
from .frames import convert, quantity_kind


def dependency_order(edges: dict[str, list[str]], path: str) -> list[str]:
    reverse = {name: [] for name in edges}
    counts = {name: len(needs) for name, needs in edges.items()}
    for name, needs in edges.items():
        for need in needs:
            if need not in reverse:
                raise ContractError("unresolved_dependency", path, f"{name} depends on missing {need}")
            reverse[need].append(name)
    queue = [name for name, count in counts.items() if not count]
    heapq.heapify(queue)
    result = []
    while queue:
        name = heapq.heappop(queue)
        result.append(name)
        for other in reverse[name]:
            counts[other] -= 1
            if counts[other] == 0:
                heapq.heappush(queue, other)
    if len(result) != len(edges):
        raise ContractError("dependency_cycle", path, ", ".join(sorted(set(edges) - set(result))))
    return result


def _operation_units(op, left, right, output, path):
    first, second, final = map(quantity_kind, (left, right, output))
    if op in ("add", "subtract") and first == second == final:
        return (output, output)
    if op == "multiply" and first == "ratio" and second == final:
        return ("1", output)
    if op in ("multiply", "divide") and second == "ratio" and first == final:
        return (output, "1")
    if op == "divide" and first == second and final == "ratio":
        return (left, left)
    raise ContractError("incompatible_unit", path, f"{op}({left}, {right}) cannot produce {output}")


def evaluate(parameters: list[dict]) -> dict[str, dict]:
    rows = {p["id"]: p for p in parameters}
    path = "/model/parameters"
    order = dependency_order({key: p["depends_on"] for key, p in rows.items()}, path)
    results = {}
    for key in order:
        p = rows[key]
        value = p.get("value")
        if p["state"] == "derived":
            left_id, right_id = p["expression"]["operands"]
            if set(p["depends_on"]) != {left_id, right_id}:
                raise ContractError("invalid_dependency", path, f"expression operands for {key} must match dependencies")
            left, right = results[left_id], results[right_id]
            op = p["expression"]["op"]
            lu, ru = _operation_units(op, left["unit"], right["unit"], p["unit"], path)
            if left["value"] is None or right["value"] is None:
                value = None
            else:
                first, second = convert(left["value"], left["unit"], lu), convert(right["value"], right["unit"], ru)
                if op == "add":
                    value = first + second
                elif op == "subtract":
                    value = first - second
                elif op == "multiply":
                    value = first * second
                else:
                    if not second:
                        raise ContractError("division_by_zero", path, key)
                    value = first / second
                if not math.isfinite(value):
                    raise ContractError("invalid_number", path, f"{key} overflowed")
        results[key] = {"state": "unknown" if value is None else "known", "unit": p["unit"], "value": value}
    return results
