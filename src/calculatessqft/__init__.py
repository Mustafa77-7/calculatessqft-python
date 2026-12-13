"""Square footage math: read tape-measure lengths and turn them into areas.

Exact unit definitions are used throughout: 1 ft = 0.3048 m, so
1 sq ft = 0.09290304 m², 1 sq yd = 9 sq ft and 1 acre = 43,560 sq ft.

Interactive calculator: https://calculatessqft.com/
Method and formulas:   https://calculatessqft.com/methodology/
"""

from __future__ import annotations

import math
import re
from typing import Dict, Iterable, Tuple

__all__ = [
    "parse_length",
    "rectangle",
    "circle",
    "triangle",
    "trapezoid",
    "rooms_total",
    "convert_area",
    "area_summary",
    "material_quantity",
    "price_per_square_foot",
    "FT_PER",
    "SQFT_PER",
]
__version__ = "1.0.0"

FT_PER: Dict[str, float] = {
    "ft": 1.0,
    "in": 1 / 12,
    "yd": 3.0,
    "m": 1 / 0.3048,
    "cm": 1 / 30.48,
    "mm": 1 / 304.8,
}
SQFT_PER: Dict[str, float] = {
    "sqft": 1.0,
    "sqin": 1 / 144,
    "sqyd": 9.0,
    "sqm": 1 / (0.3048 * 0.3048),
    "sqcm": 1 / (30.48 * 30.48),
    "acre": 43560.0,
}

_VULGAR = {"½": 0.5, "¼": 0.25, "¾": 0.75, "⅛": 0.125, "⅜": 0.375, "⅝": 0.625, "⅞": 0.875, "⅓": 1 / 3, "⅔": 2 / 3}
_ALIASES = {
    "'": "ft", "′": "ft", "ft": "ft", "feet": "ft", "foot": "ft",
    '"': "in", "″": "in", "in": "in", "inch": "in", "inches": "in",
    "yd": "yd", "yard": "yd", "yards": "yd",
    "m": "m", "meter": "m", "meters": "m", "metre": "m", "metres": "m",
    "cm": "cm", "mm": "mm",
}
_TOKEN = re.compile(
    r"(\d*\.?\d+(?:/\d+)?[½¼¾⅛⅜⅝⅞⅓⅔]?|[½¼¾⅛⅜⅝⅞⅓⅔])\s*"
    r"(feet|foot|ft|inches|inch|in|yards|yard|yd|meters|meter|metres|metre|mm|cm|m|'|′|\"|″)?"
)


def _number(tok: str) -> float:
    s = tok.strip()
    extra = 0.0
    if s and s[-1] in _VULGAR:
        extra = _VULGAR[s[-1]]
        s = s[:-1]
    if not s:
        return extra
    if re.fullmatch(r"\d+/\d+", s):
        a, b = (int(x) for x in s.split("/"))
        if b == 0:
            raise ValueError(f"Division by zero in {tok!r}")
        return a / b + extra
    if re.fullmatch(r"\d*\.?\d+", s):
        return float(s) + extra
    raise ValueError(f"Cannot read number {tok!r}")


def parse_length(value, default_unit: str = "ft") -> float:
    """Return a length in feet.

    Accepts what people type from a tape measure: ``12' 6"``, ``10 ft 9 in``,
    ``6 1/2 in``, ``5 ft 3 3/4 in``, ``3.5 m``, ``2 m 50 cm`` or a bare number
    (read in ``default_unit``). A number after feet is read as inches, so
    ``12' 6`` is 12.5 ft.
    """
    if isinstance(value, (int, float)):
        if not math.isfinite(value) or value < 0:
            raise ValueError("Length must be a non-negative number")
        return float(value) * FT_PER[default_unit]
    raw = str(value).strip().lower().replace(",", ".")
    if not raw:
        raise ValueError("Empty length")
    total = 0.0
    pending = 0.0
    last_unit = None
    seen = False
    for m in _TOKEN.finditer(raw):
        seen = True
        n = _number(m.group(1))
        if m.group(2):
            unit = _ALIASES[m.group(2)]
            total += (pending + n) * FT_PER[unit]
            pending = 0.0
            last_unit = unit
        else:
            pending += n
    leftover = re.sub(r"\s+", "", _TOKEN.sub("", raw))
    if not seen or leftover:
        raise ValueError(f"Cannot read length {value!r}")
    if pending:
        unit = "in" if last_unit == "ft" else (last_unit or default_unit)
        total += pending * FT_PER[unit]
    return total


def rectangle(length, width) -> float:
    """Area of a rectangle in square feet."""
    return parse_length(length) * parse_length(width)


def circle(diameter) -> float:
    """Area of a circle from its diameter, in square feet."""
    d = parse_length(diameter)
    return math.pi * (d / 2) ** 2


def triangle(base, height) -> float:
    """Area of a triangle from base and height, in square feet."""
    return parse_length(base) * parse_length(height) / 2


def trapezoid(a, b, height) -> float:
    """Area of a trapezoid from both parallel sides and the height, in square feet."""
    return (parse_length(a) + parse_length(b)) / 2 * parse_length(height)


def rooms_total(rooms: Iterable[Tuple[object, object]], subtract: Iterable[Tuple[object, object]] = ()) -> float:
    """Total square feet of several rectangular rooms, minus any subtract areas."""
    plus = sum(rectangle(l, w) for l, w in rooms)
    minus = sum(rectangle(l, w) for l, w in subtract)
    return plus - minus


def convert_area(value: float, from_unit: str, to_unit: str) -> float:
    """Convert an area between sqft, sqin, sqyd, sqm, sqcm and acre."""
    if from_unit not in SQFT_PER or to_unit not in SQFT_PER:
        raise ValueError(f"Units must be one of {sorted(SQFT_PER)}")
    return value * SQFT_PER[from_unit] / SQFT_PER[to_unit]


def area_summary(square_feet: float, digits: int = 2) -> Dict[str, float]:
    """Square feet, square yards and square meters, rounded."""
    return {
        "square_feet": round(square_feet, digits),
        "square_yards": round(square_feet / 9, digits),
        "square_meters": round(square_feet / SQFT_PER["sqm"], digits),
    }


def material_quantity(area_sqft: float, coverage_per_unit: float, waste_percent: float = 10) -> int:
    """Whole units (boxes, rolls, bags) needed, with a waste allowance, always rounded up."""
    if coverage_per_unit <= 0:
        raise ValueError("coverage_per_unit must be positive")
    need = area_sqft * (1 + waste_percent / 100) / coverage_per_unit
    return math.ceil(round(need, 9))


def price_per_square_foot(price: float, area_sqft: float) -> float:
    """Price divided by area."""
    if area_sqft <= 0:
        raise ValueError("area_sqft must be positive")
    return price / area_sqft
