# Test method

No setting fits every material. Find yours with two runs.

## Model

| Quantity | Formula | Used for |
|---|---|---|
| Line energy | `E = P / v` (J/mm) | Cutting |
| Area energy | `E = P / (v * i)` (J/mm²) | Engraving |

`P` is laser output in watts, `v` is speed in mm/s and `i` is line interval in mm.

With a material preset, the generator scales speed in proportion to wattage, and cut speed in inverse proportion to thickness.

These are first-order estimates. Density, moisture, glue, colour, lens, focus and air assist all change the result, so always test.

## Procedure

1. Identify the material from the supplier or its safety data sheet. If unsure, do not laser it.
2. Measure the thickness and focus the laser.
3. Coarse run:
   ```bash
   python3 lasertest.py --laser diode --preset plywood --watt 20 --thickness 4 --out coarse
   ```
4. Pick the best cells, then run a fine sweep around them:
   ```bash
   python3 lasertest.py --laser diode --preset plywood --thickness 4 --stage fine --best-engrave 100,40 --best-cut 6,85 --out fine
   ```
5. Repeat the chosen setting two or three times to confirm it cuts consistently, then record it in `results.csv`.

## Troubleshooting

| Result | Try |
|---|---|
| Nothing cuts through | Lower speed, or add passes |
| Heavy scorching | Higher speed or lower power; check air assist |
| Engraving too faint | Lower speed or higher power |
| Blurry lines | Refocus and clean the lens |

For a material that is not listed, first confirm it is safe, then start from the closest preset at low power.
