# calculatessqft

Square footage math for Python. Read lengths the way people type them from a tape measure and turn them into areas, with exact unit definitions and no dependencies.

```bash
pip install calculatessqft
```

```python
import calculatessqft as c

c.parse_length("12' 6\"")            # 12.5  (feet)
c.parse_length("5 ft 3 3/4 in")      # 5.3125
c.parse_length("3.5 m")              # 11.4829...

c.rectangle("12' 6\"", "10'")        # 125.0 sq ft
c.rooms_total([("12'", "10'"), ("11'", "9'")], subtract=[("3'", "2'")])  # 213.0
c.circle("10 ft")                    # 78.5398...
c.convert_area(1000, "sqft", "sqm")  # 92.90304
c.area_summary(125)                  # {'square_feet': 125, 'square_yards': 13.89, 'square_meters': 11.61}
c.material_quantity(120, coverage_per_unit=23.35, waste_percent=10)  # 6 boxes
```

## Rules it follows

- 1 ft = 0.3048 m exactly, so 1 sq ft = 0.09290304 m²; 1 sq yd = 9 sq ft; 1 acre = 43,560 sq ft.
- A number after feet is read as inches: `12' 6` is 12.5 ft, not 12.6 ft.
- Material counts are always rounded up.

The test suite checks every length and rectangle case in the open [known-answer dataset](https://doi.org/10.5281/zenodo.24745795).

## Need a calculator, not a library?

The [CalculatesSqft square footage calculator](https://calculatessqft.com/) handles L-shapes, circles, triangles and free-form rooms, draws each room to scale, and turns the area into flooring, paint, tile or concrete quantities. The formulas are explained on [how we calculate](https://calculatessqft.com/methodology/).

## License

MIT
