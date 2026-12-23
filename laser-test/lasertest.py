#!/usr/bin/env python3
"""Laser test sheet generator: SVG, DXF (R12), LightBurn (.lbrn) and GRBL G-code.
Python 3.8+, standard library only.  Run with -h for options."""
import argparse, colorsys, math, os
from xml.sax.saxutils import quoteattr

# Untested starting points. Speeds in mm/s, powers in % of the machine's maximum.
PRESETS = {
    'co2':   dict(es=[200,300,400,500], ep=[10,14,18,22], cs=[6,10,14], cp=[50,60,70],
                  interval=(300,15), mark=(100,12)),   # CO2 about 60 W, 6 mm cast acrylic
    'diode': dict(es=[25,50,75,100], ep=[20,35,50,65], cs=[2,4,6], cp=[70,85,100],
                  interval=(50,35), mark=(30,25)),     # blue diode about 10 W, 3 mm wood
}

# Material sweep centres: name: (engrave mm/s, engrave %, cut mm/s, cut %, thickness mm)
# cut = None means engrave/mark only. Estimated starting points, NOT tested.
REF_WATT = {'co2': 60, 'diode': 10}
MATERIALS = {
    'co2': {
        'acrylic':   (300, 15, 9, 60, 6),    'plywood':   (300, 20, 15, 45, 3),
        'mdf':       (300, 20, 15, 50, 3),   'cardboard': (400, 12, 30, 35, 3),
        'paper':     (400, 10, 100, 15, 0.3),'leather':   (300, 15, 16, 30, 2),
        'fabric':    (400, 12, 50, 25, 1),   'cork':      (300, 15, 20, 30, 3),
        'rubber':    (300, 30, 8, 50, 2.3),  'glass':     (300, 20, None, None, 4),
        'stone':     (300, 30, None, None, 10), 'anodized': (350, 20, None, None, 1),
    },
    'diode': {
        'plywood':   (50, 40, 4, 85, 3),     'mdf':       (50, 40, 3, 90, 3),
        'cardboard': (80, 25, 12, 60, 3),    'paper':     (100, 15, 30, 40, 0.3),
        'leather':   (60, 30, 6, 75, 2),     'fabric':    (100, 20, 12, 60, 1),
        'cork':      (80, 30, 8, 70, 3),     'blackacrylic': (40, 40, 2, 100, 3),
        'slate':     (30, 70, None, None, 6),'anodized':  (50, 50, None, None, 1),
    },
}
FORBIDDEN = ('PVC','VINYL','PLEATHER','FAUX','SYNTHETIC LEATHER','POLYCARBONATE','LEXAN','ABS','PTFE','TEFLON',
             'NEOPRENE','FIBERGLASS','FIBREGLASS','CARBON','EPOXY','PHENOLIC','FR4','PCB','POLYSTYRENE','FOAM',
             'HDPE','CHROME','GALVANI','BERYLLIUM','PVB')

def sweep(laser, key, stage='coarse', watt=None, thickness=None, centre=None):
    """Test ranges around a centre point. Speed scales with watts, cut speed also with 1/thickness."""
    es, ep, cs, cp, t0 = MATERIALS[laser][key]
    k = (watt or REF_WATT[laser]) / REF_WATT[laser]
    es, cs = es*k, cs*k*t0/(thickness or t0) if cs else None
    centre = centre or {}
    es, ep = centre.get('engrave', (es, ep))
    if cs: cs, cp = centre.get('cut', (cs, cp))
    fine = stage == 'fine'
    num = lambda v: int(round(v)) if v >= 10 else round(v, 1)
    pw = lambda v: min(100, max(1, int(round(v))))
    def spread(c, factors, conv):                 # keep the values distinct after clamping at 100%
        top = max(factors)
        if conv is pw and c*top > 100: c = 100/top
        return [conv(c*f) for f in factors]
    P = dict(PRESETS[laser])
    P['es'] = spread(es, (0.85,0.95,1.05,1.15) if fine else (0.5,0.75,1.25,1.75), num)
    P['ep'] = spread(ep, (0.85,0.95,1.05,1.15) if fine else (0.6,0.85,1.15,1.5), pw)
    if cs:
        P['cs'] = spread(cs, (0.8,1,1.25) if fine else (0.5,1,2), num)
        P['cp'] = spread(cp, (0.9,1,1.1) if fine else (0.75,1,1.25), pw)
    P['interval'] = (num(es), pw(ep))
    P['mark'] = (num(es/2), pw(ep))
    P['engrave_only'] = cs is None
    return P

# single-stroke font on a 4x6 grid
FONT = {'0':'10,30,41,45,36,16,05,01,10;11,35','1':'15,26,20;10,30','2':'05,16,36,45,44,00,40','3':'06,46,23,43,41,30,10,01',
'4':'30,36,02,42','5':'46,06,03,33,42,41,30,00','6':'36,16,05,01,10,30,41,42,33,03','7':'06,46,10',
'8':'13,04,05,16,36,45,44,33,13,02,01,10,30,41,42,33','9':'10,30,41,45,36,16,05,04,13,43','A':'00,04,26,44,40;02,42',
'B':'00,06,36,45,44,33,03;33,42,41,30,00','C':'45,36,16,05,01,10,30,41','D':'00,06,26,44,42,20,00','E':'46,06,00,40;03,33',
'F':'46,06,00;03,33','G':'45,36,16,05,01,10,30,41,43,23','H':'00,06;40,46;03,43','I':'10,30;20,26;16,36','J':'46,41,30,10,01',
'K':'00,06;46,02;13,40','L':'06,00,40','M':'00,06,23,46,40','N':'00,06,40,46','O':'10,01,05,16,36,45,41,30,10',
'P':'00,06,36,45,44,33,03','Q':'10,01,05,16,36,45,41,30,10;22,40','R':'00,06,36,45,44,33,03;23,40',
'S':'45,36,16,05,04,13,33,42,41,30,10,01','T':'06,46;26,20','U':'06,01,10,30,41,46','V':'06,20,46','W':'06,10,23,30,46',
'X':'00,46;06,40','Y':'06,23,46;23,20','Z':'06,46,00,40','.':'20,21','-':'13,33','/':'00,46','%':'00,46;05,16;30,41','_':'00,40',' ':''}

class Sheet:
    def __init__(s): s.layers = []                       # in burn order
    def layer(s, name, kind, speed, power, interval=0.1, order=1):
        l = dict(name=name, kind=kind, speed=speed, power=power, interval=interval, order=order, shapes=[])
        s.layers.append(l); return l
    def text(s, l, t, x, y, h=3, center=False):
        u = h / 6; adv = 5.4 * u
        if center: x -= (len(t) * adv - 1.4 * u) / 2
        for i, ch in enumerate(t.upper()):
            for st in filter(None, FONT[ch].split(';')):
                add(l, [(x + i*adv + int(p[0])*u, y + int(p[1])*u) for p in st.split(',')])

def add(l, pts, closed=False): l['shapes'].append((pts, closed))
def rect(x, y, w, h): return [(x,y),(x+w,y),(x+w,y+h),(x,y+h)]
def circ(cx, cy, r, n=72): return [(cx+r*math.cos(2*math.pi*i/n), cy+r*math.sin(2*math.pi*i/n)) for i in range(n)]

def matrix(s, mark, P, x, y, cell_w, cell_h, gap, h):
    """4x4 engrave matrix, lower-left cell block starting at x (labels) and top y."""
    for j, v in enumerate(P['es']): s.text(mark, f'S{v}', x+10+j*(cell_w+gap)+cell_w/2, y, h, True)
    for i, p in enumerate(P['ep']):
        cy = y - 2 - (i+1)*(cell_h+gap) + gap
        s.text(mark, f'P{p}', x, cy+cell_h/2-h/2, h)
        for j, v in enumerate(P['es']):
            add(s.layer(f'A S{v} P{p}', 'Scan', v, p, 0.1, 0), rect(x+10+j*(cell_w+gap), cy, cell_w, cell_h), True)

def cuts(s, mark, P, x, y, pitch_x, pitch_y, r, h, off=10):
    out = {}
    for j, v in enumerate(P['cs']): s.text(mark, f'S{v}', x+off+j*pitch_x+r, y, h, True)
    for i, p in enumerate(P['cp']):
        cy = y - 2 - r - i*pitch_y
        s.text(mark, f'P{p}', x, cy-h/2, h)
        for j, v in enumerate(P['cs']):
            out[v,p] = s.layer(f'B S{v} P{p}', 'Cut', v, p, order=2)
            add(out[v,p], circ(x+off+j*pitch_x+r, cy, r), True)
    return out

def build(P, size, material, thickness):
    s = Sheet()
    mark = s.layer('D LINES', 'Cut', *P['mark'])
    T = lambda t, x, y, h=3, c=False: s.text(mark, t, x, y, h, c)
    eo = P.get('engrave_only', False)
    k = c = None
    mid = (P['cs'][1], P['cp'][1])
    slots = [round(max(0.2, thickness)+v, 1) for v in (-0.4,-0.2,0,0.2)]
    if slots[0] <= 0: slots = [0.2, 0.4, 0.6, 0.8]
    sp, pw = P['interval']
    if size == 'mini':                                    # 100 x 100 mm
        T(f'LASER TEST {material}' if material else 'LASER TEST ________', 3, 94, 3.5)
        T('A ENGRAVE', 3, 89, 2.2)
        matrix(s, mark, P, 3, 85, 8, 7, 1.5, 2)
        if not eo:
            T('B CUT', 57, 89, 2.2)
            c = cuts(s, mark, P, 55, 85, 12, 11.5, 4.5, 2)
        T(f'D LINES S{P["mark"][0]} P{P["mark"][1]}', 3, 45, 2.2)
        x = 3
        for g in (0.3, 0.5, 1, 2):
            for k in range(int(8/g)+1): add(mark, [(x+k*g,31),(x+k*g,42)])
            T(str(g), x, 27, 2); x += 12
        for r in (2,3.5,5): add(mark, circ(57, 36.5, r), True)
        T('ABC 123', 68, 37, 3.5); T('ABC 123', 68, 31, 2)
        if not eo:
            T(f'E FIT S{mid[0]} P{mid[1]}', 3, 21, 2.2)
            k = c[mid]
            add(k, rect(3,6,12,12), True); T('12X12', 9, 2, 2, True)
            x = 20
            for w in slots:
                add(k, rect(x,6,w,12), True); T(f'{w}', x+w/2, 2, 2, True); x += max(w+4, 11)
    else:                                                 # A4 landscape
        if material: T(f'MIKROJIT LASER TEST - {material} - A4', 8, 195, 4.5)
        else:
            T('MIKROJIT LASER TEST', 8, 195, 4.5)
            for word, x, end in (('MATERIAL',98,160), ('THICK',166,212), ('DATE',218,270)):
                T(word, x, 195, 3.2); add(mark, [(x+len(word)*2.9+1,195), (end,195)])
        T('A ENGRAVE  SPEED MM/S X POWER %', 8, 185, 3.2)
        matrix(s, mark, P, 9, 177, 16, 12, 3, 3)
        if not eo:
            T('B CUT  SPEED MM/S X POWER %', 116, 185, 3.2)
            c = cuts(s, mark, P, 117, 177, 21, 19, 7.5, 3, 12.5)
        T('C INTERVAL', 206, 185, 3.2); T(f'S{sp} P{pw}', 206, 178, 3)
        for n, iv in enumerate((0.05, 0.1, 0.2)):
            x = 206 + n*26
            add(s.layer(f'C {iv}', 'Scan', sp, pw, iv, 0), rect(x,154,20,18), True); T(str(iv), x+10, 147, 3, True)
        T(f'D LINE PATTERNS  S{P["mark"][0]} P{P["mark"][1]}', 8, 97, 3.2)
        x = 8
        for g in (0.2, 0.3, 0.5, 1, 2):
            n = int(14//g)+1 if g >= 0.5 else 25
            for k in range(n): add(mark, [(x+k*g,68),(x+k*g,90)])
            T(str(g), x, 62, 2.6); x += max((n-1)*g, 8) + 5
        for r in range(2,13,2): add(mark, circ(107,78,r), True)
        for a in range(0,360,10):
            u, v = math.cos(math.radians(a)), math.sin(math.radians(a))
            add(mark, [(136+2*u,78+2*v), (136+12*u,78+12*v)])
        for k in range(9):
            add(mark, [(154+k*3,66),(154+k*3,90)]); add(mark, [(154,66+k*3),(178,66+k*3)])
        pts = [(197,78)]
        for k in range(1,23):
            dx, dy = [(1,0),(0,1),(-1,0),(0,-1)][(k-1)%4]; L = ((k+1)//2)*2.1
            pts.append((pts[-1][0]+dx*L, pts[-1][1]+dy*L))
        add(mark, pts)
        y = 90
        for h in (2,3,4,6):
            y -= h; T(f'ABC 123 H{h}', 221, y, h); y -= 3
        if not eo:
            T(f'E KERF AND FIT  CUT WITH S{mid[0]} P{mid[1]}', 8, 52, 3.2)
            k = c[mid]
            add(k, rect(10,22,20,20), True); T('20X20', 20, 14, 3, True)
            x = 42
            for w in slots:
                add(k, rect(x,22,w,20), True); T(f'{w}', x+w/2, 14, 3, True); x += max(w+12, 18)
            x += 6
            add(k, rect(x,22,20,20), True); add(k, circ(x+10,32,5), True); T('D10', x+10, 14, 3, True)
            add(k, [(x+36,22),(x+66,22),(x+51,44)], True); T('CORNER', x+51, 14, 3, True)
    # engrave first, then lines, then cuts; the layer used for zone E is cut last
    s.layers.sort(key=lambda l: (l['order'], l is k))
    return s

def colour(i):
    if i == 0: return '#000000'
    r, g, b = colorsys.hsv_to_rgb((i*0.618034) % 1, 0.85, (0.95, 0.7, 0.5)[i % 3])
    return '#%02x%02x%02x' % (round(r*255), round(g*255), round(b*255))

def write_svg(s, path, W, H):
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">',
         f'<rect width="{W}" height="{H}" fill="white"/>']
    for i, l in enumerate(s.layers):
        c = colour(i); fill = c if l['kind'] == 'Scan' else 'none'
        o.append(f'<g id="{l["name"].replace(" ","_")}" stroke="{c}" stroke-width="0.2" fill="{fill}">')
        for pts, closed in l['shapes']:
            d = 'M' + ' L'.join(f'{x:.3f} {H-y:.3f}' for x, y in pts) + (' Z' if closed else '')
            o.append(f'<path d="{d}"/>')
        o.append('</g>')
    o.append('</svg>')
    open(path, 'w').write('\n'.join(o))

ACI = [7,1,2,3,4,5,6,10,30,50,70,90,110,130,150,170,190,210,230,12,32,52,72,92,112,132,152,172,192,212,232]
def write_dxf(s, path):
    o = []
    def g(*pairs):
        for code, val in zip(pairs[::2], pairs[1::2]): o.extend((str(code), str(val)))
    g(0,'SECTION',2,'HEADER',9,'$ACADVER',1,'AC1009',9,'$INSUNITS',70,4,0,'ENDSEC',0,'SECTION',2,'ENTITIES')
    for i, l in enumerate(s.layers):
        nm = l['name'].replace(' ','_').replace('.','_')
        for pts, closed in l['shapes']:
            g(0,'POLYLINE',8,nm,62,ACI[i],66,1,70,int(closed))
            for x, y in pts: g(0,'VERTEX',8,nm,10,f'{x:.4f}',20,f'{y:.4f}')
            g(0,'SEQEND',8,nm)
    g(0,'ENDSEC',0,'EOF')
    open(path, 'w').write('\n'.join(o) + '\n')

def write_lbrn(s, path):
    o = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<LightBurnProject AppVersion="1.0.00" FormatVersion="0" MaterialHeight="0" MirrorX="False" MirrorY="False">']
    for i, l in enumerate(s.layers):
        o += [f'<CutSetting type="{l["kind"]}">', f'<index Value="{i}"/>', f'<name Value={quoteattr(l["name"])}/>',
              f'<minPower Value="{l["power"]}"/>', f'<maxPower Value="{l["power"]}"/>', f'<speed Value="{l["speed"]}"/>']
        if l['kind'] == 'Scan': o.append(f'<interval Value="{l["interval"]}"/>')
        o += [f'<priority Value="{i}"/>', '</CutSetting>']
    for i, l in enumerate(s.layers):
        for pts, closed in l['shapes']:
            n = len(pts)
            o += [f'<Shape Type="Path" CutIndex="{i}">', '<XForm>1 0 0 1 0 0</XForm>']
            o += [f'<V vx="{x:.4f}" vy="{y:.4f}"/>' for x, y in pts]
            o += [f'<P T="L" p0="{k}" p1="{(k+1)%n}"/>' for k in range(n if closed else n-1)]
            o.append('</Shape>')
    o.append('</LightBurnProject>')
    open(path, 'w').write('\n'.join(o))

def write_gcode(s, path, smax, overscan=3.0):
    """GRBL 1.1 in laser mode ($32=1). S is scaled to smax ($30)."""
    o = ['; Laser test sheet - GRBL 1.1, requires $32=1 (laser mode)',
         f'; S values assume $30={smax}. Work origin = front left corner of the sheet.',
         'G21', 'G90', 'M5', 'S0']
    for l in s.layers:
        S = round(l['power']*smax/100); F = round(l['speed']*60)
        o.append(f'; {l["name"]}  {l["speed"]} mm/s  {l["power"]}%')
        o.append('M4 S0')                       # dynamic power: follows actual speed
        if l['kind'] == 'Scan':                 # all scan shapes here are rectangles
            for pts, _ in l['shapes']:
                x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
                y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
                for n in range(int(round((y1-y0)/l['interval']))+1):
                    y = y0 + n*l['interval']
                    a, b, d = (x0, x1, 1) if n % 2 == 0 else (x1, x0, -1)
                    o += [f'G0 X{a-d*overscan:.3f} Y{y:.3f}', f'G1 X{a:.3f} S0 F{F}', f'G1 X{b:.3f} S{S}',
                          f'G1 X{b+d*overscan:.3f} S0']
        else:
            for pts, closed in l['shapes']:
                p = pts + [pts[0]] if closed else pts
                o.append(f'G0 X{p[0][0]:.3f} Y{p[0][1]:.3f}')
                o.append(f'G1 X{p[1][0]:.3f} Y{p[1][1]:.3f} S{S} F{F}')
                o += [f'G1 X{x:.3f} Y{y:.3f}' for x, y in p[2:]]
        o.append('M5')
    o += ['M5', 'S0', 'G0 X0 Y0']
    open(path, 'w').write('\n'.join(o) + '\n')

def write_frame(s, path):
    """Traces the job's outline with the laser OFF, to check position."""
    pts = [p for l in s.layers for sh, _ in l['shapes'] for p in sh]
    xs, ys = zip(*pts); x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    o = ['; Outline only, laser off', 'G21', 'G90', 'M5', 'S0']
    o += [f'G0 X{x:.3f} Y{y:.3f}' for x, y in [(x0,y0),(x1,y0),(x1,y1),(x0,y1),(x0,y0),(0,0)]]
    open(path, 'w').write('\n'.join(o) + '\n')

def nums(n):
    def f(t):
        v = [float(x) for x in t.split(',')]
        if len(v) != n or min(v) <= 0: raise argparse.ArgumentTypeError(f'need {n} positive numbers, comma separated')
        return [int(x) if x == int(x) else x for x in v]
    return f

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--laser', choices=PRESETS, default='co2')
    ap.add_argument('--size', choices=['a4','mini'], default='a4')
    ap.add_argument('--preset', help='material key; see --list')
    ap.add_argument('--list', action='store_true', help='list material keys and exit')
    ap.add_argument('--watt', type=float, help='laser output watts (co2 ref 60, diode ref 10)')
    ap.add_argument('--stage', choices=['coarse','fine'], default='coarse')
    ap.add_argument('--best-engrave', type=nums(2), help='SPEED,POWER found in the coarse run (with --stage fine)')
    ap.add_argument('--best-cut', type=nums(2), help='SPEED,POWER found in the coarse run (with --stage fine)')
    ap.add_argument('--material', default='', help='letters, digits, . - / %% (empty = write it in by hand)')
    ap.add_argument('--thickness', type=float, help='mm, sets the fit slot widths (default: co2 6, diode 3)')
    ap.add_argument('--engrave-speeds', type=nums(4)); ap.add_argument('--engrave-powers', type=nums(4))
    ap.add_argument('--cut-speeds', type=nums(3)); ap.add_argument('--cut-powers', type=nums(3))
    ap.add_argument('--s-max', type=int, default=1000, help='GRBL $30 value for G-code')
    ap.add_argument('--out', default='test', help='output path without extension')
    A = ap.parse_args()
    if A.list:
        for laser, m in MATERIALS.items(): print(f'{laser}: ' + ', '.join(m))
        return
    name = (A.material + ' ' + (A.preset or '')).upper()
    if any(w in name for w in FORBIDDEN): ap.error('this material must not be lasered: toxic or corrosive fumes, or fire')
    if A.watt is not None and not 1 <= A.watt <= 200: ap.error('--watt must be 1 to 200')
    if A.preset:
        if A.preset not in MATERIALS[A.laser]: ap.error(f'--preset for {A.laser}: ' + ', '.join(MATERIALS[A.laser]))
        t0 = MATERIALS[A.laser][A.preset][4]
        if A.thickness and not 0.5 <= A.thickness/t0 <= 2:
            print(f'warning: thickness is far from the {t0} mm reference, estimates are poor')
        if A.stage == 'fine' and not (A.best_engrave or A.best_cut): ap.error('--stage fine needs --best-engrave and/or --best-cut')
        centre = {k: v for k, v in (('engrave', A.best_engrave), ('cut', A.best_cut)) if v}
        P = sweep(A.laser, A.preset, A.stage, A.watt, A.thickness, centre)
        A.material = A.material or A.preset.upper()
        A.thickness = A.thickness or t0
    else:
        if A.watt or A.best_cut or A.best_engrave or A.stage == 'fine': ap.error('--watt, --stage and --best-* need --preset')
        P = dict(PRESETS[A.laser])
    for key, val in (('es',A.engrave_speeds), ('ep',A.engrave_powers), ('cs',A.cut_speeds), ('cp',A.cut_powers)):
        if val: P[key] = val
    if max(P['ep'] + P['cp']) > 100: ap.error('power is a percentage, 100 at most')
    bad = [c for c in A.material.upper() if c not in FONT]
    if bad: ap.error(f'--material: unsupported characters {bad}')
    t = A.thickness or (6 if A.laser == 'co2' else 3)
    if not 0.1 <= t <= 10: ap.error('--thickness must be 0.1 to 10 mm')
    s = build(P, A.size, A.material, t)
    W, H = (297, 210) if A.size == 'a4' else (100, 100)
    os.makedirs(os.path.dirname(A.out) or '.', exist_ok=True)
    write_svg(s, A.out+'.svg', W, H); write_dxf(s, A.out+'.dxf'); write_lbrn(s, A.out+'.lbrn')
    if A.laser == 'diode':
        write_gcode(s, A.out+'.gcode', A.s_max); write_frame(s, A.out+'-frame.gcode')
    pts = [p for l in s.layers for sh, _ in l['shapes'] for p in sh]
    xs, ys = zip(*pts)
    assert min(xs) >= 0 and min(ys) >= 0 and max(xs) <= W and max(ys) <= H, 'shape outside sheet'
    print(f'{A.out}: {len(s.layers)} layers, {min(xs):.1f}-{max(xs):.1f} x {min(ys):.1f}-{max(ys):.1f} mm')

if __name__ == '__main__': main()
