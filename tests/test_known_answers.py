import csv
import math
from pathlib import Path

import pytest

import calculatessqft as c

ROWS = list(csv.DictReader(open(Path(__file__).with_name("known_answer_tests.csv"), encoding="utf-8")))


def close(a, b):
    return math.isclose(a, float(b), rel_tol=1e-9, abs_tol=1e-6)


@pytest.mark.parametrize("row", [r for r in ROWS if r["category"] == "length"], ids=lambda r: r["id"])
def test_length(row):
    assert close(c.parse_length(row["input"]), row["expected"])


@pytest.mark.parametrize("row", [r for r in ROWS if r["category"] == "rectangle"], ids=lambda r: r["id"])
def test_rectangle(row):
    a, b = row["input"].split(" x ")
    assert close(c.rectangle(a, b), row["expected"])


def test_shapes_and_conversions():
    assert close(c.circle("10 ft"), 78.539816)
    assert c.triangle(10, 8) == 40
    assert c.trapezoid(10, 14, 8) == 96
    assert c.rooms_total([(12, 10), (6, 4)]) == 144
    assert c.rooms_total([(12, 10)], subtract=[(3, 2)]) == 114
    assert close(c.convert_area(1000, "sqft", "sqm"), 92.90304)
    assert close(c.convert_area(87120, "sqft", "acre"), 2)
    assert c.material_quantity(120, 23.35, 10) == 6
    assert c.material_quantity(450, 21.78, 10) == 23
    assert c.area_summary(125) == {"square_feet": 125, "square_yards": 13.89, "square_meters": 11.61}


def test_bad_input():
    with pytest.raises(ValueError):
        c.parse_length("twelve feet")
