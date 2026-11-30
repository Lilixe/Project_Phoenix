#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fichiers de decoupe 2D (DXF, millimetres) du Phoenix.

Un fichier par piece, contour exterieur ferme + percages, plus une planche
recapitulative. Toutes les pieces sont a plat et pretes pour laser, CNC ou
traçage manuel. Repere local : x vers la droite, y vers le haut de la planche.
"""
import os, math, sys
# --- chemins resolus par rapport au depot (voir GIT.md) ---
import os as _os
_ICI = _os.path.dirname(_os.path.abspath(__file__))
_GEO = _os.path.dirname(_ICI)   # dossier geometrie/
sys.path.insert(0, _os.path.join(_GEO, 'CAO_Phoenix'))
import ezdxf
from shapely.geometry import Polygon, Point
import geomPhoenix as G

OUT = _os.path.join(_GEO, 'CAO_Phoenix', 'dxf')
_os.makedirs(OUT, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
PIECES = []            # (fichier, nom, materiau, ep, L, H, aire_cm2, note)

def _poly_in(pts, d):
    """Offset interieur de d mm d'un contour ferme."""
    p = Polygon(pts).buffer(-d, join_style=2, resolution=16)
    if p.is_empty: return None
    if p.geom_type == 'MultiPolygon': p = max(p.geoms, key=lambda g: g.area)
    return list(p.exterior.coords)

def _clip(contour, trous):
    """Ne garde que la partie des percages qui tombe dans le contour."""
    C = Polygon(contour); out = []
    for t in trous:
        g = Polygon(t).intersection(C.buffer(-3.0))
        if g.is_empty or g.area < 20.0: continue
        if g.geom_type == 'MultiPolygon':
            for q in g.geoms:
                if q.area >= 20.0: out.append(list(q.exterior.coords))
        else: out.append(list(g.exterior.coords))
    return out

def ecrire(nom, contour, trous=(), materiau='', ep=0.0, note='', texte=None):
    trous = _clip(contour, trous)
    doc = ezdxf.new('R2010', setup=True)
    doc.header['$INSUNITS'] = 4                     # millimetres
    msp = doc.modelspace()
    doc.layers.add('CONTOUR', color=1)
    doc.layers.add('PERCAGE', color=3)
    doc.layers.add('REPERE',  color=5)
    xs = [p[0] for p in contour]; ys = [p[1] for p in contour]
    x0, y0 = min(xs), min(ys)
    sh = lambda P: [(p[0]-x0, p[1]-y0) for p in P]
    msp.add_lwpolyline(sh(contour), close=True, dxfattribs={'layer': 'CONTOUR'})
    for t in trous:
        msp.add_lwpolyline(sh(t), close=True, dxfattribs={'layer': 'PERCAGE'})
    L, H = max(xs)-x0, max(ys)-y0
    aire = Polygon(contour).area
    for t in trous: aire -= Polygon(t).area
    msp.add_text(texte or nom, height=max(3.0, H*0.045),
                 dxfattribs={'layer': 'REPERE'}).set_placement((2, 2))
    f = os.path.join(OUT, nom + '.dxf')
    doc.saveas(f)
    PIECES.append((nom + '.dxf', texte or nom, materiau, ep, L, H, aire/100.0, note))
    return L, H, aire/100.0

def cercle(xc, yc, r, n=64):
    return [(xc + r*math.cos(2*math.pi*i/n), yc + r*math.sin(2*math.pi*i/n)) for i in range(n)]

def rect(xc, yc, dx, dy, r=0.0):
    if r <= 0:
        return [(xc-dx/2, yc-dy/2), (xc+dx/2, yc-dy/2), (xc+dx/2, yc+dy/2), (xc-dx/2, yc+dy/2)]
    p = Polygon([(xc-dx/2, yc-dy/2), (xc+dx/2, yc-dy/2),
                 (xc+dx/2, yc+dy/2), (xc-dx/2, yc+dy/2)]).buffer(-r).buffer(r*2).buffer(-r)
    return list(p.exterior.coords)

# ─────────────────── 1. cadres de fuselage ───────────────────
def cadre(nom, x, ep, materiau, allegement=True):
    """Contour = section de fuselage a x, offset de l'epaisseur de peau.
    Percages fonctionnels : conduits, fut, tube, selon la station."""
    ext = _poly_in(G.section_poly(x, 120), G.SKIN_FUS)
    trous = []
    # conduits d'admission, deux branches
    if G.X_LIP < x <= G.X_BRANCH1:
        yc, zc = G.duct_axis(x)
        sec = G.duct_section(x, 48, wall=3.0 + 1.5)      # paroi + jeu de montage
        for s in (+1, -1):
            trous.append([(s*(yc + p[0]), zc + p[1]) for p in sec])
    # fut unique
    r = G.trunk_r(x) if x > G.X_BRANCH1 else None
    if r and x < G.X_FACE: trous.append(cercle(0, 0, r + 3.0 + 1.5))
    # turbine + ecran ceramique au pare-feu
    if abs(x - G.X_FW) < 10: trous = [cercle(0, 0, G.R_FACE + 4.5)]
    # tube de poussee
    if x > G.X_JET - 60: trous = [cercle(0, 0, G.tube_r(x) + 4.0)]
    # allegements lateraux
    if allegement:
        ys = [p[0] for p in ext]; zs = [p[1] for p in ext]
        hw, hh = (max(ys)-min(ys))/2, (max(zs)-min(zs))/2
        zc0 = (max(zs)+min(zs))/2
        for s in (+1, -1):
            c = rect(s*hw*0.55, zc0 + hh*0.30, hw*0.32, hh*0.30, r=6)
            ok = Polygon(ext).buffer(-8).contains(Polygon(c))
            if ok and not any(Polygon(c).intersects(Polygon(t)) for t in trous):
                trous.append(c)
    return ecrire(nom, ext, trous, materiau, ep,
                  'cadre de fuselage, station x %.0f mm' % x, texte=nom)

print('── cadres de fuselage ──')
for x0, x1, nm in G.CADRES:
    x = 0.5*(x0+x1); ep = x1-x0
    mat = 'CTP aviation 8 mm' if nm != 'pare-feu' else 'CTP 8 mm + inox 0,3 mm cote feu'
    if nm in ('F5', 'F6'): mat = 'CTP aviation 8 mm, semelles carbone UD'
    L, H, A = cadre('cadre_%s' % nm.replace('-', '_'), x, ep, mat,
                    allegement=(nm not in ('pare-feu',)))
    print('  %-10s x %6.1f  %6.1f x %6.1f mm   %6.1f cm2' % (nm, x, L, H, A))

# ─────────────────── 2. caisson central ───────────────────
print('── caisson central (x 1150-1364) ──')
C = G.CAISSON
for nm, zc, lab in (('pont_superieur', C['z_sup'], 'pont superieur'),
                    ('pont_inferieur', C['z_inf'], 'pont inferieur')):
    ext = rect((C['x0']+C['x1'])/2, 0, C['x1']-C['x0'], C['dy'], r=10)
    tr = [cercle((C['x0']+C['x1'])/2, 0, G.R_FACE + 4.5)]
    L, H, A = ecrire('caisson_%s' % nm, ext, tr, 'carbone/mousse 10 mm', C['t_pont'],
                     'pont de caisson central, z %+.0f' % zc, texte=lab)
    print('  %-16s %6.1f x %6.1f mm   %6.1f cm2' % (lab, L, H, A))
for s, lab in ((+1, 'ame laterale D'), (-1, 'ame laterale G')):
    ext = rect((C['x0']+C['x1'])/2, -1.0, C['x1']-C['x0'], 102.0, r=8)
    L, H, A = ecrire('caisson_ame_%s' % ('D' if s > 0 else 'G'), ext, [],
                     'carbone/mousse 10 mm', C['t_ame'],
                     'ame de caisson central, y %+.0f' % (s*C['y_ame']), texte=lab)
    print('  %-16s %6.1f x %6.1f mm   %6.1f cm2' % (lab, L, H, A))

# ─────────────────── 3. poutres de derive ───────────────────
print('── poutres de derive ──')
P = G.POUTRE_DER
for s, lab in ((+1, 'poutre de derive D'), (-1, 'poutre de derive G')):
    ext = rect((P['x0']+P['x1'])/2, P['zc'], P['x1']-P['x0'], P['dz'], r=10)
    tr = [rect(P['x0']+80, P['zc'], 70, P['dz']*0.45, r=10),
          rect(P['x0']+200, P['zc'], 70, P['dz']*0.45, r=10)]
    L, H, A = ecrire('poutre_derive_%s' % ('D' if s > 0 else 'G'), ext, tr,
                     'carbone/mousse 14 mm', P['t'],
                     'ame de derive, y %+.0f, x %.0f-%.0f' % (s*P['y'], P['x0'], P['x1']),
                     texte=lab)
    print('  %-20s %6.1f x %6.1f mm   %6.1f cm2' % (lab, L, H, A))

# ─────────────────── 4. ames de longeron (developpees) ───────────────────
print('── ames de longeron (patron a plat) ──')
def longeron(nom, f, y0, y1, ep, lab):
    P0 = (f(y0), y0, G.wz(y0)); P1 = (f(y1), y1, G.wz(y1))
    dx, dy, dz = P1[0]-P0[0], P1[1]-P0[1], P1[2]-P0[2]
    Ltot = math.hypot(math.hypot(dx, dy), dz)
    beta = math.atan2(abs(dz), math.hypot(dx, dy))     # inclinaison du longeron
    n = 60; up, lo = [], []
    for i in range(n+1):
        y = y0 + (y1-y0)*i/n
        x = f(y); c = G.wing_chord(y); xl = G.wing_le(y)
        h = G.naca_half(G.wing_t(y), (x-xl)/c)*c - G.SKIN_AILE
        u = Ltot*i/n
        up.append((u,  h*math.cos(beta)))
        lo.append((u, -h*math.cos(beta)))
    ext = up + lo[::-1]
    L, H, A = ecrire(nom, ext, [], 'ame carbone/mousse, semelles UD', ep, lab, texte=lab)
    print('  %-22s longueur %6.1f mm, hauteur %5.1f -> %4.1f mm, %6.1f cm2'
          % (lab, Ltot, 2*up[0][1], 2*up[-1][1], A))
    return Ltot
longeron('longeron_avant_ame', G.X_SPAR_AV, 110.0, 700.0, 26.0, 'longeron avant')
longeron('longeron_arriere_ame', G.X_SPAR_AR, 130.0, 686.0, 20.0, 'longeron arriere')

# ─────────────────── 5. nervures d'aile ───────────────────
print('── nervures d aile ──')
NERV = [(110.0, 'emplanture'), (180.0, 'jonction becquet'), (250.0, ''),
        (340.0, 'fin de cellule'), (420.0, ''), (550.0, ''), (686.0, 'bout d elevon')]
for y, note in NERV:
    prof = G.wing_profile(y, 90)
    ext = _poly_in(prof, G.SKIN_AILE)
    tr = []
    xa, xb = G.X_SPAR_AV(y), G.X_SPAR_AR(y)
    for xc_, w in ((0.5*(G.wing_le(y)+xa), 0.45*(xa-G.wing_le(y))),
                   (0.5*(xa+xb), 0.40*(xb-xa))):
        c0 = Polygon(ext)
        hh = 0
        for p in ext:
            if abs(p[0]-xc_) < w/2: hh = max(hh, abs(p[1]-G.wz(y)))
        if hh > 8 and w > 20:
            h_ = rect(xc_, G.wz(y), w, max(6.0, 2*hh*0.5), r=5)
            if c0.buffer(-6).contains(Polygon(h_)): tr.append(h_)
    L, H, A = ecrire('nervure_y%03d' % int(y), ext, tr, 'CTP 3 mm ou carbone/mousse', 3.0,
                     ('nervure d aile, y %.0f mm' % y) + ((' — ' + note) if note else ''),
                     texte='nervure y %.0f' % y)
    print('  y %3.0f  corde %6.1f  %6.1f x %5.1f mm  %6.1f cm2  %s'
          % (y, G.wing_chord(y), L, H, A, note))

# ─────────────────── 6. derives ───────────────────
print('── derives ──')
def profil_derive(c, t=0.08, n=70):
    up = [(c*(i/n),  G.naca_half(t, i/n)*c) for i in range(n+1)]
    lo = [(c*(i/n), -G.naca_half(t, i/n)*c) for i in range(n, -1, -1)]
    return up + lo[1:-1]
for c, lab, nm in ((G.FIN_C_ROOT, 'derive — profil de pied', 'derive_profil_pied'),
                   (G.FIN_C_TIP,  'derive — profil de saumon', 'derive_profil_saumon')):
    L, H, A = ecrire(nm, profil_derive(c), [], 'gabarit', 0.0, lab, texte=lab)
    print('  %-26s corde %6.1f mm, epaisseur %4.1f mm, %5.1f cm2' % (lab, c, H, A))
V = G.VF
ext = [(0, 0), (V['c'], 0), (V['c']*0.55, -V['h']), (V['c']*0.18, -V['h'])]
for s, lab in ((+1, 'derive ventrale D'), (-1, 'derive ventrale G')):
    L, H, A = ecrire('derive_ventrale_%s' % ('D' if s > 0 else 'G'), ext, [],
                     'carbone/mousse 6 mm', 6.0,
                     'derive ventrale, pied x %.0f, y %+.0f, inclinaison %.0f deg'
                     % (V['x0'], s*V['y'], V['cant']), texte=lab)
    print('  %-20s %6.1f x %5.1f mm   %5.1f cm2' % (lab, L, H, A))

# ─────────────────── 7. gabarits de section de fuselage ───────────────────
print('── gabarits de section de fuselage (plug / moule) ──')
doc = ezdxf.new('R2010', setup=True); doc.header['$INSUNITS'] = 4
msp = doc.modelspace(); doc.layers.add('SECTION', color=1); doc.layers.add('REPERE', color=5)
col = 0; row = 0
for x in range(0, 2001, 100):
    sec = G.section_poly(float(x), 120)
    if not sec or len(sec) < 4: continue
    ox, oy = col*280.0, -row*260.0
    msp.add_lwpolyline([(p[0]+ox, p[1]+oy) for p in sec], close=True,
                       dxfattribs={'layer': 'SECTION'})
    msp.add_line((ox-10, oy), (ox+10, oy), dxfattribs={'layer': 'REPERE'})
    msp.add_line((ox, oy-10), (ox, oy+10), dxfattribs={'layer': 'REPERE'})
    msp.add_text('x = %d' % x, height=8, dxfattribs={'layer': 'REPERE'}).set_placement((ox-100, oy-110))
    col += 1
    if col == 7: col = 0; row += 1
doc.saveas(os.path.join(OUT, 'gabarits_sections_fuselage.dxf'))
PIECES.append(('gabarits_sections_fuselage.dxf', 'gabarits de section, 21 stations',
               'gabarit', 0.0, 0, 0, 0, 'sections tous les 100 mm, croix d axe reperee'))
print('  21 sections, tous les 100 mm, avec croix d axe')

# ─────────────────── recapitulatif ───────────────────
import csv
with open(os.path.join(OUT, '_liste_pieces_dxf.csv'), 'w', newline='') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['fichier', 'piece', 'materiau', 'epaisseur_mm', 'L_mm', 'H_mm', 'aire_cm2', 'note'])
    for p in PIECES: w.writerow([p[0], p[1], p[2], '%.1f' % p[3], '%.1f' % p[4],
                                 '%.1f' % p[5], '%.1f' % p[6], p[7]])
print('\n%d fichiers DXF ecrits dans %s' % (len(PIECES), OUT))

# ─────────────────── 8. pieces thermiques et divers (patrons a plat) ───────────────────
print('── pieces thermiques, patrons a plat ──')
def bande(nom, L, H, materiau, ep, lab):
    ext = [(0,0),(L,0),(L,H),(0,H)]
    l,h,a = ecrire(nom, ext, [], materiau, ep, lab, texte=lab)
    print('  %-30s %7.1f x %5.1f mm  (%.0f cm2)' % (lab, l, h, a)); return a
# anneau d inox de levre : developpee du cercle de culot
r_lev = 56.4
bande('anneau_levre_inox', 2*math.pi*r_lev, 20.0, 'inox 304 recuit 0,5 mm', 0.5,
      'anneau de levre de culot — developpee, R %.1f mm' % r_lev)
# garnissage reflechissant de baie arriere : cylindre O113, x 1590-2000
bande('garnissage_baie_arriere', 2*math.pi*56.5, 410.0,
      'feuille alu 0,05 mm sur support verre', 0.05,
      'garnissage reflechissant de baie — developpee O113 x 410')
# ecran ceramique O104, x 1370-1620
bande('ecran_ceramique', 2*math.pi*52.0, 250.0, 'ceramique souple + peau inox', 1.5,
      'ecran thermique de turbine — developpee O104 x 250')
# ─────────────────── 9. nervures d elevon et de charniere ───────────────────
print('── nervures d elevon ──')
for y, lab in ((130.0, 'elevon interne, bord interne'), (300.0, 'elevon interne, bord externe'),
               (310.0, 'elevon externe, bord interne'), (686.0, 'elevon externe, bord externe')):
    c = G.wing_chord(y); xl = G.wing_le(y); xh = G.X_SPAR_AR(y)
    prof = G.wing_profile(y, 90)
    ext = [p for p in prof if p[0] >= xh - 1.0]
    if len(ext) < 4: continue
    ext = _poly_in(ext + [ext[0]], G.SKIN_AILE) if Polygon(ext).is_valid else ext
    L, H, A = ecrire('nervure_elevon_y%03d' % int(y), ext, [], 'CTP 2 mm', 2.0,
                     'nervure d elevon, y %.0f, corde de volet %.1f mm' % (y, c*(1-G.HINGE)),
                     texte='elevon y %.0f' % y)
    print('  y %3.0f  corde de volet %5.1f mm  %6.1f x %5.1f mm  (%s)' % (y, c*(1-G.HINGE), L, H, lab))
