#!/usr/bin/env python3
"""Ten extra 100 x 100 mm test sheets: SVG, DXF, LightBurn (+ G-code for diode). Untested settings."""
import argparse, math, os
import lasertest as L

INFO = {
    'ramp':     'Power ramp: 20 power steps at one speed',
    'matrix':   'Engrave matrix: 5 speeds x 5 powers',
    'focus':    'Focus ramp: tilt the board; the thinnest line marks the focus height',
    'size':     'Dimension check: 100 x 80 frame, 50 mm circle, diagonals',
    'offset':   'Scan offset: bidirectional bars; jagged edges mean offset needs tuning',
    'corners':  'Corners and acceleration: the same shapes at three speeds',
    'text':     'Smallest readable text',
    'comb':     'Slot fit: nine widths around the material thickness, plus a 20 mm gauge piece',
    'finger':   'Finger joint: four kerf compensation values',
    'hinge':    'Living hinge: three line spacings',
}

def make(name, P, t):
    s = L.Sheet(); add = L.add
    es, ep = P['mark'][0], P['mark'][1]                       # line marking
    cs, cp = P['cs'][1], P['cp'][1]                           # cutting
    fs, fp = P['es'][1], P['ep'][1]                           # fill engraving
    mark = s.layer('LINES', 'Cut', es, ep, order=1)
    T = lambda txt, x, y, h=3, c=False: s.text(mark, str(txt), x, y, h, c)
    cut = lambda nm='CUT', order=3: s.layer(nm, 'Cut', cs, cp, order=order)
    title = {'ramp':'POWER RAMP','matrix':'ENGRAVE MATRIX','focus':'FOCUS RAMP','size':'DIMENSION CHECK',
             'offset':'SCAN OFFSET','corners':'CORNERS','text':'TEXT SIZE','comb':'SLOT FIT',
             'finger':'FINGER JOINT','hinge':'LIVING HINGE'}[name]
    T(title, 3, 94, 3.5)
    if name == 'ramp':
        T(f'SPEED {fs}', 60, 94, 3)
        for i in range(20):
            p = (i+1)*5; x = 6 + (i % 5)*19; y = 70 - (i//5)*20
            add(s.layer(f'P{p}', 'Scan', fs, p, 0.1, 0), L.rect(x, y, 14, 12), True)
            T(f'P{p}', x+7, y-4, 2.5, True)
    elif name == 'matrix':
        base_s, base_p = P['es'][1], P['ep'][1]
        sp = [round(base_s*f) for f in (0.5,0.75,1,1.5,2)]
        pw = [min(100, max(1, round(base_p*f))) for f in (0.5,0.75,1,1.3,1.6)]
        for j, v in enumerate(sp): T(f'S{v}', 20+j*16, 86, 2.5, True)
        for i, p in enumerate(pw):
            y = 70 - i*15; T(f'P{p}', 2, y+4, 2.5)
            for j, v in enumerate(sp):
                add(s.layer(f'S{v} P{p} {i}{j}', 'Scan', v, p, 0.1, 0), L.rect(14+j*16, y, 12, 11), True)
    elif name == 'focus':
        for i in range(19):
            x = 9 + i*4.6
            add(mark, [(x,40), (x,75)]); T(i-9, x, 34 if i % 2 == 0 else 28, 2.2, True)
        T('TILT BOARD LEFT TO RIGHT', 3, 15, 3); T('NOTE HEIGHT AT THINNEST LINE', 3, 8, 3)
    elif name == 'size':
        add(mark, L.rect(0.5, 8, 99, 80), True); add(mark, L.circ(50, 48, 25, 144), True)
        add(mark, [(0.5,8), (99.5,88)]); add(mark, [(0.5,88), (99.5,8)])
        T('FRAME 99 X 80   CIRCLE 50', 3, 2, 3)
    elif name == 'offset':
        for j, f in enumerate((0.5,1,1.5,2)):
            v = round(P['es'][1]*f); x = 8 + j*23
            l = s.layer(f'S{v}', 'Scan', v, fp, 0.1, 0); T(f'S{v}', x+8, 82, 3, True)
            for k in range(6): add(l, L.rect(x, 14+k*11, 16, 5), True)
    elif name == 'corners':
        for j, f in enumerate((0.5,1,2)):
            v = round(es*f); l = s.layer(f'S{v}', 'Cut', v, ep, order=2); y = 64 - j*30
            T(f'S{v}', 2, y+9, 2.5)
            add(l, [(14+k*4, y + (20 if k % 2 else 2)) for k in range(8)])
            pts = [(58+(10 if i%2==0 else 4)*math.cos(math.pi*i/8+math.pi/2), y+11+(10 if i%2==0 else 4)*math.sin(math.pi*i/8+math.pi/2)) for i in range(16)]
            add(l, pts, True)
            add(l, L.rect(73, y+2, 18, 18), True); add(l, L.circ(82, y+11, 3), True)
    elif name == 'text':
        y = 86
        for h in (1.5, 2, 2.5, 3, 4, 5, 6, 8):
            y -= h + 3
            T(f'H{h}', 3, y, h); T('ABCDEFGHIJ 0123456789'[:int(76/(0.9*h))], 22, y, h)
    elif name == 'comb':
        l = cut()
        for i in range(9):
            w = round(t - 0.5 + i*0.1, 1); x = 6 + (i % 5)*19; y = 62 - (i//5)*30
            add(l, L.rect(x, y, w, 20), True); T(w, x+w/2, y-5, 2.8, True)
        add(l, L.rect(76, 32, 20, 20), True); T('GAUGE', 86, 27, 2.8, True)
        T(f'MATERIAL {t} MM', 3, 6, 3)
    elif name == 'finger':
        l = cut(); w = 6.0; d = min(t, 8)
        def piece(x0, y0, parity, c):
            base = 7
            is_tab = lambda i: i % 2 == parity
            edge = [i*w for i in range(6)]
            for i in range(1, 5): edge[i] += c/2 if is_tab(i-1) else -c/2
            pts = [(x0, y0), (x0+30, y0)]
            for i in range(4, -1, -1):
                h = base + (d if is_tab(i) else 0)
                pts += [(x0+edge[i+1], y0+h), (x0+edge[i], y0+h)]
            add(l, pts, True)
        for r, c in enumerate((0.0, 0.1, 0.2, 0.3)):
            y = 6 + r*21
            piece(3, y, 0, c); piece(39, y, 1, c); T(f'K {c}', 74, y+5, 3)
    elif name == 'hinge':
        lines = cut('HINGE', 2); outline = cut('OUTLINE', 3)
        for j, gap in enumerate((1.5, 2.0, 3.0)):
            x0 = 3 + j*33; y0, y1 = 12, 80; mid = (y0+y1)/2
            add(outline, L.rect(x0, y0, 28, y1-y0), True); T(gap, x0+14, 5, 3, True)
            for i in range(int(18/gap)+1):
                x = x0 + 5 + i*gap
                if i % 2 == 0: add(lines, [(x,y0), (x,mid-3)]); add(lines, [(x,mid+3), (x,y1)])
                else: add(lines, [(x,y0+5), (x,y1-5)])
    s.layers.sort(key=lambda l: l['order'])
    return s

def pair(t):
    v = [float(x) for x in t.split(',')]
    if len(v) != 2 or v[0] <= 0 or not 0 < v[1] <= 100: raise argparse.ArgumentTypeError('use SPEED,POWER')
    return [int(x) if x == int(x) else x for x in v]

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--laser', choices=['co2','diode','both'], default='both')
    ap.add_argument('--thickness', type=float, help='mm (default: co2 6, diode 3)')
    ap.add_argument('--engrave', type=pair, help='SPEED,POWER for fill engraving')
    ap.add_argument('--cut', type=pair, help='SPEED,POWER for cutting')
    ap.add_argument('--out', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'files', 'extra'))
    A = ap.parse_args()
    if A.thickness and not 1 <= A.thickness <= 8: ap.error('--thickness must be 1 to 8 mm')
    os.makedirs(A.out, exist_ok=True)
    for laser in (['co2','diode'] if A.laser == 'both' else [A.laser]):
        P = dict(L.PRESETS[laser])
        if A.engrave: P['es'] = [A.engrave[0]]*4; P['ep'] = [A.engrave[1]]*4
        if A.cut: P['cs'] = [A.cut[0]]*3; P['cp'] = [A.cut[1]]*3
        t = A.thickness or (6 if laser == 'co2' else 3)
        for name in INFO:
            s = make(name, P, t)
            pts = [p for l in s.layers for sh, _ in l['shapes'] for p in sh]
            assert all(0 <= x <= 100 and 0 <= y <= 100 for x, y in pts), name
            assert len(s.layers) <= 30, name
            out = os.path.join(A.out, f'{laser}-{name}')
            L.write_svg(s, out+'.svg', 100, 100); L.write_dxf(s, out+'.dxf'); L.write_lbrn(s, out+'.lbrn')
            if laser == 'diode': L.write_gcode(s, out+'.gcode', 1000); L.write_frame(s, out+'-frame.gcode')
        print(f'{laser}: {len(INFO)} sheets')

if __name__ == '__main__': main()
