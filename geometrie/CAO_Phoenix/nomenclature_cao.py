#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nomenclature de fabrication : les 52 elements avec leurs cotes finales."""
import sys, math, csv, os
# --- chemins resolus par rapport au depot (voir GIT.md) ---
import os as _os
_ICI = _os.path.dirname(_os.path.abspath(__file__))
_GEO = _os.path.dirname(_ICI)   # dossier geometrie/
sys.path.insert(0, _os.path.join(_GEO, 'implantation_Phoenix')); sys.path.insert(0, _os.path.join(_GEO, 'CAO_Phoenix'))
import nomenclaturePhoenix as N
import geomPhoenix as G

GRP = {'prop':'propulsion', 'air':'admission', 'fuel':'carburant', 'stru':'structure',
       'serv':'servos', 'avio':'avionique', 'gear':'train'}
MAT = {
 'turbine K-142G4':'—  (KingTech, acheté)', 'ecran ceramique':'céramique souple + peau inox',
 'tuyere directe':'inox 321 ou titane 0,5 mm', 'pompe + vannes':'— (acheté)',
 'boitier ECU':'— (acheté)', 'filtre carburant':'— (acheté)', 'pattes de tube x3':'inox 304 1,5 mm',
 'pare-feu':'CTP 8 mm + inox 0,3 mm côté feu', 'cadre F1':'CTP aviation 8 mm',
 'cadre F2':'CTP aviation 8 mm', 'cadre F3':'CTP aviation 8 mm',
 'cadre-anneau F5':'CTP 8 mm + semelles carbone UD', 'F6':'CTP 8 mm + semelles carbone UD',
 'longeron avant':'âme carbone/mousse 26 mm, semelles UD 15 mm²',
 'longeron arriere':'âme carbone/mousse 20 mm, semelles UD 7,5 mm²',
 'pont superieur':'carbone/mousse 10 mm', 'pont inferieur':'carbone/mousse 10 mm',
 'ame laterale D':'carbone/mousse 10 mm', 'ame laterale G':'carbone/mousse 10 mm',
 'poutre de derive D':'carbone/mousse 14 mm', 'poutre de derive G':'carbone/mousse 14 mm',
 'ecope dorsale D':'PETG-CF imprimé', 'ecope dorsale G':'PETG-CF imprimé',
 'ecope ventrale':'PETG-CF imprimé',
 'conduit caret droit':'PA12 ou PETG-CF imprimé, paroi 1,5 mm',
 'conduit caret gauche':'PA12 ou PETG-CF imprimé, paroi 1,5 mm',
 'fut O82 + fusion':'PA12 ou PETG-CF imprimé, paroi 1,5 mm',
 'reservoir-selle':'vessie kérosène + berceau imprimé',
 "cellules de BA d'aile":'vessies kérosène, 2 par panneau',
 'UAT dorsal':'— (acheté)', 'train principal D':'— (retract acheté)',
 'train principal G':'— (retract acheté)', 'puits de train avant':'CTP + carbone',
 'gyro iGyro SAT II':'— (PowerBox 3610, acheté)',
}
def cotes(it):
    k, p = it['k'], it['p']
    if k == 'box':
        x0, x1, yc, dy, zc, dz = p
        return ('%.0f x %.0f x %.0f' % (x1-x0, dy, dz),
                'x %.0f-%.0f, y %+.0f, z %+.0f' % (x0, x1, yc, zc))
    if k == 'cyl':
        x0, x1, yc, zc, r = p
        return ('L %.0f, O%.0f' % (x1-x0, 2*r), 'x %.0f-%.0f, axe y %+.0f z %+.0f' % (x0, x1, yc, zc))
    if k == 'duct':
        tab = p[0]
        L = sum(math.dist(tab[i][:3], tab[i+1][:3]) for i in range(len(tab)-1)) \
            if len(tab[0]) >= 3 else 0.0
        return ('longueur dévelop. %.0f' % L, 'x %.0f-%.0f' % (tab[0][0], tab[-1][0]))
    if k == 'spar':
        kind, wid, y0, y1 = p
        f = G.X_SPAR_AV if kind == 'av' else G.X_SPAR_AR
        P0 = (f(y0), y0, G.wz(y0)); P1 = (f(y1), y1, G.wz(y1))
        L = math.dist(P0, P1)
        h0 = 2*(G.naca_half(G.wing_t(y0), (f(y0)-G.wing_le(y0))/G.wing_chord(y0))*G.wing_chord(y0))
        h1 = 2*(G.naca_half(G.wing_t(y1), (f(y1)-G.wing_le(y1))/G.wing_chord(y1))*G.wing_chord(y1))
        return ('L %.0f, h %.0f->%.0f, larg. %.0f' % (L, h0, h1, wid),
                'y %.0f a %.0f, x %.0f a %.0f (par panneau)' % (y0, y1, f(y0), f(y1)))
    if k == 'tank':
        x0, x1, z = p
        return ('x %.0f-%.0f, plafond z %+.0f' % (x0, x1, z), '1,67 L utiles')
    if k == 'wingtank':
        return ('y %.0f a %.0f, BA -> longeron' % p, '4,09 L utiles, 2 vessies par panneau')
    if k == 'prof':
        tab = p[0]
        return ('L %.0f, O%.0f -> O%.0f' % (tab[-1][0]-tab[0][0], 2*tab[0][1], 2*tab[-1][1]),
                'x %.0f-%.0f' % (tab[0][0], tab[-1][0]))
    return ('—', '—')

rows = []
for it in N.I:
    d, pos = cotes(it)
    rows.append([GRP.get(it['g'], it['g']), it['n'], it['m'], d, pos,
                 MAT.get(it['n'], 'composite carbone/mousse')])
rows.sort(key=lambda r: (r[0], -r[2]))
OUT = _os.path.join(_GEO, 'CAO_Phoenix')
_os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'nomenclature_fabrication.csv'), 'w', newline='') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['groupe', 'piece', 'masse_g', 'cotes_mm', 'position', 'matiere'])
    w.writerows(rows)
tot = {}
for r in rows: tot[r[0]] = tot.get(r[0], 0) + r[2]
cur = None
for r in rows:
    if r[0] != cur:
        cur = r[0]; print('\n── %s : %d pieces, %d g ──' % (cur, sum(1 for q in rows if q[0]==cur), tot[cur]))
    print('  %-26s %5d g  %-32s %s' % (r[1], r[2], r[3], r[4]))
print('\nTOTAL elements implantes : %d pieces, %d g' % (len(rows), sum(tot.values())))
