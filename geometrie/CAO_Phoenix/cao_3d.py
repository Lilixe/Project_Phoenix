#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Modeles 3D du Phoenix : enveloppe externe (STEP + STL) et pieces
imprimables (STL). Unites : millimetres."""
import os, sys, math
# --- chemins resolus par rapport au depot (voir GIT.md) ---
import os as _os
_ICI = _os.path.dirname(_os.path.abspath(__file__))
_GEO = _os.path.dirname(_ICI)   # dossier geometrie/
sys.path.insert(0, _os.path.join(_GEO, 'CAO_Phoenix'))
import cadquery as cq
import geomPhoenix as G
V = cq.Vector
OUT = _os.path.join(_GEO, 'CAO_Phoenix', '3d'); os.makedirs(OUT, exist_ok=True)
_os.makedirs(OUT, exist_ok=True)
PIECES = []

def loft(ws, ruled=True):
    return cq.Workplane(obj=cq.Solid.makeLoft(ws, ruled))

def _wire(pts, x):
    return cq.Workplane('YZ').workplane(offset=x).polyline(
        [(p[0], p[1]) for p in pts]).close().wire().val()

def exporter(obj, nom, fmts=('stl',), note='', materiau=''):
    sh = obj.val() if hasattr(obj, 'val') else obj
    for f in fmts:
        p = os.path.join(OUT, '%s.%s' % (nom, f))
        cq.exporters.export(obj if hasattr(obj, 'val') else cq.Workplane(obj=sh), p,
                            exportType=f.upper(), tolerance=0.05 if f == 'stl' else None)
    try:
        bb = sh.BoundingBox(); vol = sh.Volume()/1000.0
        dims = (bb.xlen, bb.ylen, bb.zlen)
    except Exception:
        dims, vol = (0, 0, 0), 0.0
    PIECES.append((nom, '+'.join(fmts), dims, vol, materiau, note))
    print('  %-28s %6.0f x %5.0f x %5.0f mm   %8.1f cm3   %s'
          % (nom, dims[0], dims[1], dims[2], vol, note))
    return sh

# ─────────────────── 1. enveloppe externe ───────────────────
print('── enveloppe externe ──')
secs = []
for (x, hw, zb, zt, zc) in G.FUSE:
    p = G.section_poly(x, 96)
    if p and len(p) > 3: secs.append(_wire(p, x))
fus = loft(secs, False)

# aile : loft de profils, les deux demi-ailes
def aile(signe):
    ws = []
    for y in (0.0, 60.0, 120.0, G.LERX_Y, 260.0, 340.0, 420.0, 520.0, 620.0, G.Y_TIP):
        prof = G.wing_profile(y, 70)
        pts = [(p[0], p[1]) for p in prof]
        ws.append(cq.Workplane('XZ').workplane(offset=-signe*y).polyline(pts).close().wire().val())
    return loft(ws)
# verriere
cw = []
for x, w, zb, zt in G.CANOPY:
    N = 26
    pts = [(w*math.cos(math.pi*k/N), zb + (zt-zb)*max(0.0, math.sin(math.pi*k/N))**0.85)
           for k in range(N+1)]
    cw.append(cq.Workplane('YZ').workplane(offset=x).polyline(pts).close().wire().val())
corps = fus.union(loft(cw), clean=False)
corps = corps.union(aile(+1), clean=False).union(aile(-1), clean=False)

# derives
def derive(signe):
    cr, ct, h = G.FIN_C_ROOT, G.FIN_C_TIP, G.FIN_H
    cant = math.radians(G.FIN_CANT); sw = math.tan(math.radians(G.FIN_SWEEP))
    ws = []
    for f in (0.0, 1.0):
        c = cr + (ct-cr)*f
        x0 = G.FIN_X_ROOT + sw*h*f
        yy = signe*(G.FIN_Y_ROOT + math.sin(cant)*h*f)
        zz = G.FIN_Z0 + math.cos(cant)*h*f
        pts = [(x0 + c*(i/40), G.naca_half(0.08, i/40)*c) for i in range(41)]
        pts += [(x0 + c*(i/40), -G.naca_half(0.08, i/40)*c) for i in range(40, -1, -1)][1:-1]
        ws.append(cq.Workplane('XZ').workplane(offset=-yy).polyline(
            [(p[0], zz + p[1]) for p in pts]).close().wire().val())
    return loft(ws)
for s in (+1, -1):
    try: corps = corps.union(derive(s), clean=False)
    except Exception as e: print('   derive %+d : %s' % (s, type(e).__name__))

env = exporter(corps, 'enveloppe_externe_Phoenix', ('step', 'stl'),
               'ligne externe complete, pour plug et moules', 'reference')

# ─────────────────── 2. conduits d admission ───────────────────
print('── conduits imprimables ──')
def conduit(signe, wall=1.5):
    xs = [p[0] for p in G.DUCT_PATH]
    xs = [G.X_LIP] + [x for x in xs if x > G.X_LIP] + [G.X_BRANCH1]
    xs = sorted(set(xs))
    out, inn = [], []
    for x in xs:
        yc, zc = G.duct_axis(x)
        so = G.duct_section(x, 56, wall=wall)
        si = G.duct_section(x, 56, wall=0.0)
        out.append(_wire([(signe*(yc+p[0]), zc+p[1]) for p in so], x))
        inn.append(_wire([(signe*(yc+p[0]), zc+p[1]) for p in si], x))
    return loft(out).cut(loft(inn))
for s, lab in ((+1, 'D'), (-1, 'G')):
    exporter(conduit(s), 'conduit_caret_%s' % lab, ('stl', 'step'),
             'branche d admission, paroi 1,5 mm, x 648-1210', 'PA12 ou PETG-CF')

# ─────────────────── 3. fut de fusion ───────────────────
print('── fut de fusion ──')
xs = [G.X_BRANCH1 + i*(G.X_FACE - G.X_BRANCH1)/12 for i in range(13)]
out, inn = [], []
for x in xs:
    r = G.trunk_r(x) or G.R_FACE
    out.append(cq.Workplane('YZ').workplane(offset=x).circle(r + 1.5).wire().val())
    inn.append(cq.Workplane('YZ').workplane(offset=x).circle(r).wire().val())
fut = loft(out).cut(loft(inn))
exporter(fut, 'fut_fusion_O82', ('stl', 'step'),
         'collecteur en Y -> O82, paroi 1,5 mm, x 1210-1375', 'PA12 ou PETG-CF')

# ─────────────────── 4. tube de poussee ───────────────────
print('── tube de poussee ──')
out, inn = [], []
for x, r in G.TUBE_OUT:
    out.append(cq.Workplane('YZ').workplane(offset=x).circle(r).wire().val())
    inn.append(cq.Workplane('YZ').workplane(offset=x).circle(r - 0.5).wire().val())
tube = loft(out).cut(loft(inn))
exporter(tube, 'tube_poussee', ('step', 'stl'),
         'tuyere directe O52 -> O53, paroi 0,5 mm, x 1610-2000 — a rouler en inox',
         'inox 321 ou titane 0,5 mm')

# ─────────────────── 5. ecopes d ouie ───────────────────
print('── ecopes d ouie ──')
ECOPES = [('ecope_dorsale_D', 1386.0, 1474.0,  53.0, 56.0,  80.0),
          ('ecope_dorsale_G', 1386.0, 1474.0, -53.0, 56.0,  80.0),
          ('ecope_ventrale',  1406.0, 1494.0,   0.0, 50.0, -98.0)]
for nm, x0, x1, yc, dy, zc in ECOPES:
    h, t = 14.0, 2.0
    s = math.copysign(1.0, zc)
    o = (cq.Workplane('XY').workplane(offset=zc).rect(x1-x0, dy).extrude(s*h)
         .translate((0.5*(x0+x1), yc, 0)))
    i = (cq.Workplane('XY').workplane(offset=zc + s*t).rect(x1-x0-2*t, dy-2*t)
         .extrude(s*(h-t)).translate((0.5*(x0+x1), yc, 0)))
    exporter(o.cut(i), nm, ('stl',), 'hotte d ouie, 14 mm, parois 2 mm', 'PETG-CF')

# ─────────────────── 6. pattes de tube ───────────────────
print('── pattes de suspension de tube ──')
pat = cq.Workplane('XY')
for k in range(3):
    a = math.radians(90 + k*120)
    pat = pat.union(cq.Workplane('XY').workplane(offset=-10.0)
                    .center(1657.0, 0).rect(14, 20).extrude(20)
                    .translate((0, 0, 0)).rotate((1657, 0, 0), (1, 0, 0), math.degrees(a)))
exporter(pat, 'pattes_tube_x3', ('stl',),
         '3 pattes a 120 deg, x 1650-1664 — a decouper dans de l inox 1,5 mm',
         'inox 304, 1,5 x 20 x 60 mm')

import csv
with open(os.path.join(OUT, '_liste_pieces_3d.csv'), 'w', newline='') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['piece', 'formats', 'L_mm', 'l_mm', 'h_mm', 'volume_cm3', 'materiau', 'note'])
    for p in PIECES:
        w.writerow([p[0], p[1], '%.1f' % p[2][0], '%.1f' % p[2][1], '%.1f' % p[2][2],
                    '%.1f' % p[3], p[4], p[5]])
print('\n%d pieces 3D ecrites dans %s' % (len(PIECES), OUT))
