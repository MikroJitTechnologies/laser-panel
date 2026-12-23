#!/usr/bin/env python3
"""Regenerate the ready-made 100 x 100 mm coarse sheet for every material."""
import lasertest as L
import os
here = os.path.dirname(os.path.abspath(__file__))
rows = []
for laser, mats in L.MATERIALS.items():
    for key, (*_, t) in mats.items():
        P = L.sweep(laser, key)
        s = L.build(P, 'mini', key.upper() if key != 'blackacrylic' else 'BLK ACRYLIC', t)
        out = f'{here}/files/materials/{laser}-{key}'
        os.makedirs(os.path.dirname(out), exist_ok=True)
        L.write_svg(s, out+'.svg', 100, 100); L.write_lbrn(s, out+'.lbrn')
        if laser == 'diode': L.write_gcode(s, out+'.gcode', 1000); L.write_frame(s, out+'-frame.gcode')
        rng = lambda v: f'{min(v)}-{max(v)}'
        cut = 'engrave only' if P['engrave_only'] else f"{rng(P['cs'])} / {rng(P['cp'])}%"
        rows.append(f"| {laser} | `{key}` | {t} | {rng(P['es'])} / {rng(P['ep'])}% | {cut} |")
open(f'{here}/MATERIALS.md', 'w').write('''# Material presets (coarse sweep ranges)

Estimates for a 60 W CO2 and a 10 W diode laser. **Untested.** Confirm that your material is safe first ([SAFETY](../SAFETY.md)).
Cells show speed in mm/s, then power.

| Laser | Material | Thickness (mm) | Engrave | Cut |
|---|---|---|---|---|
''' + '\n'.join(rows) + '\n')
print(len(rows), 'materials')
