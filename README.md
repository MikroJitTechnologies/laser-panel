# Laser Test Kit

Ready-to-run test sheets for finding engrave and cut settings on CO2 and diode lasers, with a generator for making your own.

> [!WARNING]
> **Untested.** These files have not been burned on a real machine or opened in LightBurn. Every setting is an estimated starting point. Check it on screen, start low and watch the first run.

![A4 test sheet](images/test-a4.png)

## Quick start

1. Read [SAFETY.md](SAFETY.md) and confirm your material is safe to laser.
2. Pick a file from the tables below.
3. Check the settings in your software, then run the sheet on scrap material.
4. Choose the best cells and run a fine pass ([method](laser-test/METHOD.md)).

## Pick a file

General sheets are in [`laser-test/files/`](laser-test/files), named `<laser>-<size>`.

| Machine | Software | Files |
|---|---|---|
| CO2 (e.g. Ruida) | LightBurn | `co2-a4.lbrn`, `co2-mini.lbrn` |
| CO2 | RDWorks and others | `co2-*.dxf` (set speed and power yourself) |
| Diode (GRBL) | LightBurn | `diode-a4.lbrn`, `diode-mini.lbrn` |
| Diode (GRBL) | LaserGRBL, UGS | `diode-*.gcode` (needs `$32=1`) |
| Other | Anything that opens SVG | `*.svg` (set speed and power yourself) |

| Size | Work area needed | Approximate diode G-code run time |
|---|---|---|
| `a4` | 285 x 200 mm | 30 min |
| `mini` | 100 x 100 mm | 10 min |

**By material:** 22 ready-made 100 x 100 mm sheets are in [`laser-test/files/materials/`](laser-test/files/materials). See their ranges in [MATERIALS.md](laser-test/MATERIALS.md).

## What the sheet tests

| Zone | Tests | Look for |
|---|---|---|
| A | Engrave speed x power | Crisp, even marking without scorching |
| B | Cut speed x power | Clean cut through at the lowest power |
| C | Line interval (A4 only) | Solid fill without over-burning |
| D | Lines and small text | Sharpness and focus |
| E | Kerf and slot fit (cut materials) | The slot that fits your part |

## Extra tests

Ten more 100 x 100 mm sheets for CO2 and diode lasers, in [`laser-test/files/extra/`](laser-test/files/extra).

![Extra test sheets](images/test-extra.png)

| File name | Tests |
|---|---|
| `ramp` | 20 power steps at one speed |
| `matrix` | 5 x 5 engrave speed and power grid |
| `focus` | Focus height, using a tilted board |
| `size` | Dimensional accuracy: frame, circle, diagonals |
| `offset` | Bidirectional scan alignment |
| `corners` | Corner quality and acceleration |
| `text` | Smallest readable text |
| `comb` | Slot fit around the material thickness |
| `finger` | Finger joint kerf compensation |
| `hinge` | Living hinge line spacing |

Change settings with `python3 extra_tests.py --laser co2 --thickness 3 --cut 15,45 --engrave 300,20 --out my`.

## Make your own

Python 3.8 or newer, no extra packages.

```bash
cd laser-test
python3 lasertest.py --list                      # material names
python3 lasertest.py --laser diode --preset plywood --watt 20 --thickness 4 --out my/plywood
```

See [laser-test/README.md](laser-test/README.md) for all options.

## Limitations

- Made for CO2 and diode lasers. Fiber lasers are not supported.
- No single set of values works for every material or machine.
- Machines with closed software may only accept the SVG or DXF files.

## Contributing

Tested a sheet on your machine? Open an issue or pull request with your laser type, wattage, material, thickness and best settings.

## License

[MIT](LICENSE). The MikroJit name is not covered.
