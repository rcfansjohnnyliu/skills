"""Canonical design truth for six product-neutral mesh reconstruction benchmarks."""


def circle(diameter):
    return {"kind": "circle", "diameter": diameter}


def rectangle(width, depth):
    return {"kind": "rectangle", "width": width, "depth": depth}


def hole(diameter, x=0, y=0, *, end=None):
    result = {"center": [x, y], "diameter": diameter}
    if end is not None:
        result["end_diameter"] = end
    return result


def _model(name, profile, height, holes=(), sections=()):
    part = {"id": "fixture", "profile": profile, "height": height, "holes": list(holes)}
    if sections:
        part["axial_features"] = [
            {"id": f"section_{index+1}", "kind": "section_extrusion", "profile": shape,
             "height": depth, "holes": list(openings), "depends_on": [f"section_{index}"] if index else []}
            for index, (shape, depth, openings) in enumerate(sections)
        ]
    return {"schema_version": "0.1", "name": name, "units": "mm", "parts": [part], "occurrences": []}


def _edge_case(kind, end):
    model = _model(f"Radial {kind}", circle(24), 12)
    model["parts"][0]["edge_finish"] = {"kind": kind, "size": 2, "end": end}
    return model


def models():
    bracket = {"kind": "polygon", "vertices": [
        [-18, -15], [18, -15], [18, -4], [-5, -4], [-5, 15], [-18, 15],
    ]}
    return {
        "01-cylinder": _model("Cylinder", circle(24), 12),
        "02-posed-bracket": _model("Orthogonal L bracket", bracket, 7, [hole(5, -11, 5)]),
        "03-blind-sleeve": _model("Blind sleeve", circle(30), 16, sections=[
            (circle(30), 6, []), (circle(30), 10, [hole(8, 2, -1)]),
        ]),
        "04-stepped-shaft": _model("Three diameter shaft", circle(30), 15, sections=[
            (circle(30), 4, []), (circle(18), 6, []), (circle(26), 5, []),
        ]),
        "05-curved-housing": _model("Cylindrical thin-wall housing", circle(32), 18, sections=[
            (circle(32), 4, []), (circle(32), 9, [hole(24)]), (circle(32), 5, [hole(28)]),
        ]),
        "06-combined-part": _model("Boss, through holes and countersink", rectangle(34, 28), 12, sections=[
            (rectangle(34, 28), 6, [hole(4, -5), hole(4, 5)]),
            (circle(22), 4, [hole(4, -5), hole(4, 5)]),
            (circle(22), 2, [hole(4, -5, end=8), hole(4, 5)]),
        ]),
        "07-chamfer": _edge_case("chamfer", "upper"),
        "08-fillet": _edge_case("fillet", "lower"),
        "09-groove": _model("Annular groove", circle(30), 14, sections=[
            (circle(30), 4, []), (circle(18), 6, []), (circle(30), 4, []),
        ]),
    }
