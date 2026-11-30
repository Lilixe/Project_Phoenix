#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Polaire equilibree et performances aux CG DEFINITIFS (drapage mixte)."""
import math
# --- chemins resolus par rapport au depot (voir GIT.md) ---
import os as _os
_ICI = _os.path.dirname(_os.path.abspath(__file__))
_GEO = _os.path.dirname(_ICI)   # dossier geometrie/
exec(open(_os.path.join(_GEO, 'equilibrage_Phoenix', 'equil.py')).read().split("print('\\n=== 5.")[0])
FOYER = 1306.6
ETATS = [(1257.0, 9907., 'selle pleine, cellules vides'),
         (1241.1, 11564., 'cellules a 50 %'),
         (1229.2, 13220., 'cellules pleines')]
CZMAX = {}
print('=== polaire equilibree, CG definitifs ===')
for cg, mg, lab in ETATS:
    cmdx = cmd(cg)
    print('\n  --- %s : %.0f g, CG %.1f, marge %.2f %%, Cm_delta %+.5f ---'
          % (lab, mg, cg, (FOYER-cg)/C/1000.*100, cmdx))
    print('    alpha  Cz propre  elevon  Cz equil.  Cx equil.  trainee trim')
    czm = 0.
    for a, cz, cx, cm_pp, cn in POL:
        cm_cg = cm_pp + cn*(cg-X_PP)/(C*1000.)
        d = -cm_cg/cmdx ; cze = cz + CZD*d ; dcx = K_TRIM*d*d
        czm = max(czm, cze)
        print('    %4.0f    %.3f    %5.2f    %.3f     %.4f     %4.1f N @50 m/s'
              % (a, cz, d, cze, cx+dcx, dcx*0.5*RHO*2500*S))
    CZMAX[cg] = czm
    vs = math.sqrt(2*mg/1000.*G/(RHO*S*czm))
    print('    Cz max equilibre %.3f -> Vs %.1f m/s = %.0f km/h, 1,4 Vs = %.0f km/h'
          % (czm, vs, vs*3.6, vs*1.4*3.6))

def cx_eq(cz_t, cg):
    cmdx = cmd(cg) ; pts=[]
    for a, cz, cx, cm_pp, cn in POL:
        d = -(cm_pp + cn*(cg-X_PP)/(C*1000.))/cmdx
        pts.append((cz + CZD*d, cx + K_TRIM*d*d, d))
    pts.sort()
    if cz_t <= pts[0][0] or cz_t >= pts[-1][0]: return None
    for i in range(len(pts)-1):
        if pts[i][0] <= cz_t <= pts[i+1][0]:
            f=(cz_t-pts[i][0])/(pts[i+1][0]-pts[i][0])
            return pts[i][1]+f*(pts[i+1][1]-pts[i][1]), pts[i][2]+f*(pts[i+1][2]-pts[i][2])
print('\n=== virage soutenu (poussee 112 N, trainee de trim comprise) ===')
print('  %-30s' % '' + ''.join('%14s' % ('%.0f km/h'%v) for v in (108,130,160,180)))
for cg, mg, lab in ETATS:
    row = []
    for vkmh in (108.,130.,160.,180.):
        V=vkmh/3.6 ; q=0.5*RHO*V*V*S ; W=mg/1000.*G ; best=None ; n=1.0
        while n < 9.0:
            r = cx_eq(n*W/q, cg)
            if r and r[0]*q <= POUSSEE: best=(n, V*V/(G*math.sqrt(max(n*n-1,1e-9))))
            n += 0.01
        row.append('%5.2f g /%3.0f m' % best if best else '     -      ')
    print('  %-30s' % lab + ''.join('%14s' % c for c in row))
