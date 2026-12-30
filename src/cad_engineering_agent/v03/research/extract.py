"""Deterministic, bounded extraction from visible HTML and text snapshots."""

from dataclasses import dataclass, field
from decimal import Decimal
from html.parser import HTMLParser
import json
import math
from pathlib import PurePosixPath
import re
from urllib.parse import urljoin, urlsplit

from ..bundles import pointer
from ..contracts import parse
from .providers import AcquisitionError, public_https


_HIDDEN = {"script", "style", "template", "noscript"}
_CAD_SUFFIXES = {".step", ".stp", ".igs", ".iges", ".sldprt", ".sldasm", ".f3d", ".sat", ".x_t"}
_CAD_LABEL = re.compile(r"\b(?:3d[ -]+cad|cad[ -]+(?:models?|data|files?|download|library|configurator)|download[ -]+cad)\b", re.I)
_QUANTITIES = {
    "mm": ("length", "mm", "1"), "cm": ("length", "mm", "10"), "m": ("length", "mm", "1000"),
    "in": ("length", "mm", "25.4"), "µm": ("length", "mm", "0.001"),
    "kg": ("mass", "g", "1000"), "g": ("mass", "g", "1"),
    "N": ("force", "N", "1"), "kN": ("force", "N", "1000"),
    "deg": ("angle", "deg", "1"), "1": ("dimensionless", "1", "1"),
}


def clean(value):
    return " ".join(value.split())


class _VisibleHTML(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.hidden = None
        self.text, self.rows, self.links = [], [], []
        self.row, self.cell, self.link = None, None, None
        self.structured, self._json_data = [], None
        self.feed(text)
        self.close()

    def handle_starttag(self, tag, attributes):
        if self.hidden:
            return
        if tag in _HIDDEN:
            self.hidden = tag
            if tag == "script" and dict(attributes).get("type", "").lower() == "application/ld+json":
                self._json_data = []
        elif tag == "tr":
            self.row, self.cell = [], None
        elif tag in {"td", "th"} and self.row is not None:
            self.cell = []
        elif tag == "a" and dict(attributes).get("href"):
            attributes = dict(attributes)
            self.link = (attributes["href"], [value for key in ("aria-label", "title") if (value := attributes.get(key))])

    def handle_endtag(self, tag):
        if self.hidden:
            if self.hidden == tag:
                self.hidden = None
                if self._json_data is not None:
                    self.structured.append("".join(self._json_data))
                    self._json_data = None
        elif tag in {"td", "th"} and self.cell is not None:
            self.row.append(clean(" ".join(self.cell)))
            self.cell = None
        elif tag == "tr" and self.row is not None:
            if self.row:
                self.rows.append(self.row)
            self.row, self.cell = None, None
        elif tag == "a" and self.link is not None:
            href, label = self.link
            self.links.append((href, clean(" ".join(label))))
            self.link = None

    def handle_data(self, data):
        if self._json_data is not None:
            self._json_data.append(data)
        if self.hidden or not data.strip():
            return
        self.text.append(data)
        if self.cell is not None:
            self.cell.append(data)
        if self.link is not None:
            self.link[1].append(data)


@dataclass
class Corpus:
    text: str
    rows: list = field(default_factory=list)
    links: list = field(default_factory=list)
    json_object: dict | None = None
    products: list = field(default_factory=list)

    @classmethod
    def from_source(cls, source):
        try:
            decoded = source.content.decode(source.encoding, errors="strict").removeprefix("\ufeff")
        except (LookupError, UnicodeDecodeError) as exc:
            raise AcquisitionError("Source text could not be decoded with its declared character encoding") from exc
        if source.media_type in {"text/html", "application/xhtml+xml"}:
            html = _VisibleHTML(decoded)
            products = [item for payload in html.structured for item in _products(payload)]
            return cls(clean(" ".join(html.text)), html.rows, html.links, products=products)
        if source.media_type == "application/json":
            return cls(clean(decoded), json_object=parse(decoded))
        if source.media_type in {"text/plain", "text/csv"}:
            return cls(clean(decoded))
        raise AcquisitionError(f"No text parser for {source.media_type}")

    def includes_model(self, part_number):
        return re.search(rf"(?<![\w-]){re.escape(part_number)}(?![\w-])", self.text, re.I) is not None

    def product_identifiers(self):
        return sorted({item[key] for item in self.products for key in ("mpn", "sku", "model") if key in item})


def _between(text, prefix, suffix, expected):
    prefix, suffix = clean(prefix), clean(suffix)
    valid = re.compile(r"^\s*([+-]?\d{1,12}(?:[.,]\d{1,12})?)\s*$" if expected == "number"
                       else r"^\s*(\S.{0,251}?)\s*$")
    suffix_pattern = re.compile(re.escape(suffix), re.I)
    matches = []
    for match in re.finditer(re.escape(prefix), text, re.I):
        begin = match.end()
        next_field = suffix_pattern.search(text, begin, begin + 256 + len(suffix))
        if next_field:
            end = next_field.start()
            field = valid.fullmatch(text[begin:end])
            if field:
                matches.append((field[1], {"method": "text_between", "char_range": [begin, end],
                                           "prefix": prefix, "suffix": suffix}))
    return matches


def _products(payload):
    try:
        root = json.loads(payload)
    except (json.JSONDecodeError, RecursionError):
        return []
    pending = list(root) if isinstance(root, list) else [root]
    products = []
    while pending:
        item = pending.pop()
        if not isinstance(item, dict):
            continue
        if isinstance(item.get("@graph"), list):
            pending.extend(item["@graph"])
        kind = item.get("@type")
        if kind != "Product" and not (isinstance(kind, list) and "Product" in kind):
            continue
        row = {}
        for key in ("name", "mpn", "sku", "model", "manufacturer", "brand"):
            value = item.get(key)
            if isinstance(value, dict):
                value = value.get("name")
            if isinstance(value, str) and clean(value) and len(value) <= 256:
                row[key] = clean(value)
        if row:
            products.append(row)
    return products


def _row_cells(rows, rule):
    match_cell = rule["match_cell"]
    target = rule["cell_index"]
    return [(row[target], {"method": "table_cell", "row": index + 1, "cell": target + 1,
                           "match_cell": match_cell})
            for index, row in enumerate(rows) if target < len(row) and match_cell in row]


def _normalize(raw, rule):
    if rule["value_type"] == "text":
        if not isinstance(raw, str) or not clean(raw) or len(raw) > 256:
            raise ValueError("text value must be nonempty and no longer than 256 characters")
        return clean(raw), {"value": clean(raw)}
    match = re.fullmatch(r"([+-]?\d{1,12}(?:[.,]\d{1,12})?)\s*(.*?)", str(raw).strip())
    if not match:
        raise ValueError("number is not an unambiguous decimal value")
    separator = rule.get("decimal_separator", ".")
    other = "," if separator == "." else "."
    if other in match[1]:
        raise ValueError("number uses a decimal separator not declared for this source field")
    unit = rule["unit"]
    if match[2] and clean(match[2]) != unit:
        raise ValueError("unit in source field differs from the declared unit")
    number = Decimal(match[1].replace(",", "."))
    quantity, normalized_unit, factor = _QUANTITIES[unit]
    new = float(number * Decimal(factor))
    if not math.isfinite(new):
        raise ValueError("normalized value is outside numeric range")
    return float(number), {"value": new, "unit": normalized_unit, "quantity": quantity}


def extract_claim(corpus, rule):
    """Return one supported value and stable locator, or raise for missing/ambiguous text."""
    selector = rule["selector"]
    kind = selector["kind"]
    if kind == "table_cell":
        matches = _row_cells(corpus.rows, selector)
    elif kind == "text_between":
        matches = _between(corpus.text, selector["prefix"], selector["suffix"], rule["value_type"])
    else:
        matches = [] if corpus.json_object is None else [
            (pointer(corpus.json_object, selector["pointer"]),
             {"method": "json_pointer", "pointer": selector["pointer"]}),
        ]
    if not matches:
        raise ValueError("selector found no matching value")
    try:
        parsed = [(_normalize(raw, rule), locator) for raw, locator in matches]
    except (ValueError, KeyError) as exc:
        raise ValueError(f"selector found an unusable value: {exc}") from exc
    if any(item[0] != parsed[0][0] for item in parsed[1:]):
        raise ValueError("selector found conflicting values in the same source")
    (original, normalized), locator = parsed[0]
    return {"original_value": original, "normalized": normalized, "locator": locator,
            **({"original_unit": rule["unit"]} if "unit" in rule else {})}


def cad_links(corpus, base_uri):
    """Return candidate locators only. This function does not retrieve CAD assets."""
    if not base_uri:
        return []
    result = {}
    for href, label in corpus.links:
        uri = urljoin(base_uri, href)
        try:
            public_https(uri)
        except AcquisitionError:
            continue
        suffix = PurePosixPath(urlsplit(uri).path).suffix.lower()
        is_file = suffix in _CAD_SUFFIXES
        if is_file or _CAD_LABEL.search(label):
            result[uri] = {"url": uri, "kind": "cad_file_locator" if is_file else "cad_portal_locator",
                           "format": suffix[1:] if is_file else None}
    return [result[uri] for uri in sorted(result)]
