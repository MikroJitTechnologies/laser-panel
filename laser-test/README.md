# Laser test sheet

## Built-in values of the general sheets (untested)

| | CO2 (about 60 W, 6 mm acrylic) | Diode (about 10 W, 3 mm wood) |
|---|---|---|
| Engrave | 200-500 mm/s, 10-22% | 25-100 mm/s, 20-65% |
| Cut | 6-14 mm/s, 50-70% | 2-6 mm/s, 70-100% |
| Fit slots | 6 mm | 3 mm |

Adjust these for a different wattage or material. Blue diode lasers cannot cut clear acrylic.

## Running a sheet

1. Lay the material flat and focus the laser.
2. Check every layer's speed and power before pressing Start.
3. **G-code only:** set `$32=1` (laser mode). If `$30` is not 1000, regenerate with `--s-max`. Set the work origin at the front left corner of the sheet, then run `*-frame.gcode` (laser off) to check the position.
4. Zone E is cut with the middle setting of zone B. If it does not cut through, change that layer and run zone E again.
5. Kerf is about the drawn square size (20 or 12 mm) minus the measured size.
6. Record the results in `results.csv`.

## Generator options

| Option | Meaning |
|---|---|
| `--laser co2\|diode` | Laser type (default `co2`) |
| `--size a4\|mini` | Sheet size (default `a4`) |
| `--preset NAME` | Material preset; `--list` shows the names |
| `--watt N` | Laser output in watts (presets assume CO2 60, diode 10) |
| `--thickness MM` | Material thickness |
| `--stage coarse\|fine` | Wide or narrow sweep |
| `--best-engrave S,P` / `--best-cut S,P` | Best cell from the coarse run, for the fine run |
| `--material TEXT` | Title printed on the sheet |
| `--engrave-speeds`, `--engrave-powers` | Four values each |
| `--cut-speeds`, `--cut-powers` | Three values each |
| `--s-max N` | GRBL `$30` value |
| `--out PATH` | Output path without extension |

Each run writes SVG, DXF and LightBurn files, plus G-code for diode lasers.

`python3 make_materials.py` rebuilds all the material sheets and `MATERIALS.md`.

See also [METHOD.md](METHOD.md), [MATERIALS.md](MATERIALS.md) and [SAFETY](../SAFETY.md).
