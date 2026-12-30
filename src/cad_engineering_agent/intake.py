"""Compile a bounded bilingual design or measured-reconstruction prompt."""

import re
import unicodedata


NUMBER = r"(\d+(?:\.\d+)?)"
UNIT = r"(?:mm|毫米)"
TRIPLE = rf"{NUMBER}\s*[x×*]\s*{NUMBER}\s*[x×*]\s*{NUMBER}\s*{UNIT}"
SEPARATOR = r"[\s,，、]+"
PLATE_EN = r"(?:rectangular\s+plate|rectangle|plate)"
PLATE_ZH = r"(?:矩形板|长方形板|矩形块)"
BASES = (
    ("rectangle", rf"{TRIPLE}\s*{PLATE_EN}"),
    ("rectangle", rf"{PLATE_EN}\s*{TRIPLE}"),
    ("rectangle", rf"{TRIPLE}\s*(?:的\s*)?{PLATE_ZH}"),
    ("rectangle", rf"{PLATE_ZH}{SEPARATOR}{TRIPLE}"),
    ("rectangle", rf"长\s*{NUMBER}\s*{UNIT}{SEPARATOR}宽\s*{NUMBER}\s*{UNIT}"
                  rf"{SEPARATOR}厚\s*{NUMBER}\s*{UNIT}\s*(?:的\s*)?{PLATE_ZH}"),
    ("circle", rf"(?:cylinder|disk|disc){SEPARATOR}diameter\s+{NUMBER}\s*{UNIT}"
               rf"{SEPARATOR}(?:height|thickness)\s+{NUMBER}\s*{UNIT}"),
    ("circle", rf"(?:圆柱|圆盘){SEPARATOR}直径\s*{NUMBER}\s*{UNIT}"
               rf"{SEPARATOR}(?:高|高度|厚|厚度)\s*{NUMBER}\s*{UNIT}"),
    ("circle", rf"直径\s*{NUMBER}\s*{UNIT}{SEPARATOR}(?:高度|高|厚度|厚)\s*"
               rf"{NUMBER}\s*{UNIT}\s*(?:的\s*)?(?:圆柱|圆盘)"),
)
HOLES = (
    rf"\s+with\s+(?:a\s+|one\s+)?(?:centered|central)\s+{NUMBER}\s*{UNIT}\s+through[ -]hole",
    rf"\s+with\s+(?:a\s+|one\s+)?{NUMBER}\s*{UNIT}\s+(?:centered|central)\s+through[ -]hole",
    rf"{SEPARATOR}中心\s*(?:打|有|开)?\s*(?:一个)?\s*直径\s*{NUMBER}\s*{UNIT}\s*(?:的\s*)?通孔",
    rf"{SEPARATOR}中心通孔\s*直径\s*{NUMBER}\s*{UNIT}",
)
INTENTS = (
    ("reverse", r"(?:reverse engineer|reconstruct|逆向重建|逆向|重建)"),
    ("design", r"(?:design|make|create|设计|制作|创建)"),
)


def compile_prompt(
    prompt: str, *, source: str | None = None, evidence_status: str | None = None,
) -> tuple[dict, str]:
    if not isinstance(prompt, str) or not 0 < len(prompt) <= 2048:
        raise ValueError("Prompt must contain 1–2048 characters")
    content = unicodedata.normalize("NFKC", prompt).strip().casefold().rstrip(".。")
    for intent, prefix in INTENTS:
        match = re.match(prefix + r"\s*(?:an?\s+|the\s+|一个\s*)?", content)
        if match:
            content = content[match.end():]
            break
    else:
        intent = "design"

    holes = []
    for pattern in HOLES:
        match = re.search(pattern + "$", content)
        if match:
            holes.append({"center": [0, 0], "diameter": float(match[1])})
            content = content[:match.start()]
            break

    for kind, pattern in BASES:
        match = re.fullmatch(pattern, content)
        if match:
            dimensions = [float(value) for value in match.groups()]
            break
    else:
        raise ValueError("Unsupported or incomplete prompt. Supply a rectangular plate or "
                         "cylinder in mm, with an optional single centered through-hole. "
                         "For other supported layouts, provide MDS JSON.")

    name = "Rectangular plate" if kind == "rectangle" else "Cylinder"
    profile = {"kind": kind}
    if kind == "rectangle":
        profile.update(width=dimensions[0], depth=dimensions[1])
    else:
        profile["diameter"] = dimensions[0]
    model = {
        "schema_version": "0.1",
        "name": name,
        "units": "mm",
        "parts": [{"id": "part", "profile": profile, "height": dimensions[-1], "holes": holes}],
        "occurrences": [],
    }
    if intent == "reverse" and not (source and source.strip()):
        raise ValueError("Reverse engineering requires --source with the measurement reference")
    if evidence_status not in (None, "measured", "nominal", "estimated"):
        raise ValueError("Unknown evidence status")
    if evidence_status and not (source and source.strip()):
        raise ValueError("Evidence status requires a source")
    if source and source.strip():
        model["evidence"] = [{
            "source": source.strip(), "note": prompt.strip(),
            "status": evidence_status or ("estimated" if intent == "reverse" else "nominal"),
        }]
    return model, intent
