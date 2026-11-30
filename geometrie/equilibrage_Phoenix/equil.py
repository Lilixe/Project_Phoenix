#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Re-equilibrage de la polaire Phoenix au CG reel de l'implantation.
Reconstruit la polaire propre a partir du document du 08/11, puis la transporte."""
import math
C, S, RHO, G = 0.7196, 0.878, 1.225, 9.80665
X_PP   = 1191.5                       # point de post-traitement OpenFOAM
X_DOC  = 1246.9                       # CG implantation rev E, base du doc du 08/11
CMD_PP, CZD = 0.0104, -0.0219         # par degre RELEVE, au point de post-traitement
K_TRIM = 9.2e-5
POUSSEE = 112.0

# --- polaire propre reconstruite ---
# alpha, Cz propre, delta d equilibre lu au doc (CG 1246,9), Cx equilibre lu au doc
DOC = [(6., 0.297, 3.0, 0.0278), (9., 0.454, 4.8, 0.0531), (12., 0.602, 6.4, 0.0967),
       (18., 0.809, 8.3, 0.2404), (21., 0.871, 7.9, 0.3108)]
def cmd(x):  return CMD_PP + CZD*(x - X_PP)/(C*1000.)
print('=== 1. autorite d elevon selon le point de reduction ===')
for x, lab in ((X_PP,'post-traitement OpenFOAM'), (X_DOC,'CG rev E (base du doc)'),
               (1258.9,'CG selle pleine'), (1262.8,'CG + ferrures thermiques'),
               (1235.3,'CG tout plein')):
    print('  x %6.1f mm : Cm_delta %+.5f /deg   (%s)' % (x, cmd(x), lab))

CMD_DOC = cmd(X_DOC)
POL = []
for a, cz, d, cxe in DOC:
    cm_doc = -d*CMD_DOC                       # il etait equilibre, donc Cm(CG doc) = -delta*Cmd
    cx_propre = cxe - K_TRIM*d*d
    cn = cz*math.cos(math.radians(a)) + cx_propre*math.sin(math.radians(a))
    cm_pp = cm_doc - cn*(X_DOC - X_PP)/(C*1000.)
    POL.append((a, cz, cx_propre, cm_pp, cn))
print('\n=== 2. polaire propre reconstruite, ramenee au point de post-traitement ===')
print('   alpha   Cz      Cx      C_N    Cm@1191,5')
for a, cz, cx, cm, cn in POL:
    print('  %5.0f  %.3f  %.4f  %.3f   %+.4f' % (a, cz, cx, cn, cm))

print('\n=== 3. foyer : les deux ajustements du doc, et ce qu ils donnent ===')
for nm, f in (('ajuste 0-12 deg (retenu)', 1306.6), ('ajuste 6-9 deg', 1321.0)):
    print('  %-26s foyer %.1f mm :' % (nm, f))
    for cg, lab in ((1264.8,'a vide'), (1262.8,'selle pleine'), (1235.3,'tout plein')):
        print('      CG %6.1f (%-12s) marge %5.2f %%   plancher 5 %% a CG %.1f'
              % (cg, lab, (f-cg)/(C*1000.)*100, f-0.05*C*1000.))

print('\n=== 4. polaire equilibree aux trois CG reels ===')
for cg, mg, lab in ((1264.8, 8857., 'a vide'), (1262.8, 10208., 'selle pleine'),
                    (1235.3, 13521., 'tout plein')):
    cmdx = cmd(cg)
    print('\n  --- CG %.1f mm, %.0f g (%s), Cm_delta %+.5f ---' % (cg, mg, lab, cmdx))
    print('    alpha  Cz propre  elevon  Cz equil.  perte   Cx equil.  trainee trim')
    for a, cz, cx, cm_pp, cn in POL:
        cm_cg = cm_pp + cn*(cg - X_PP)/(C*1000.)
        d = -cm_cg/cmdx
        cz_e = cz + CZD*d
        dcx = K_TRIM*d*d
        print('    %4.0f    %.3f    %5.2f    %.3f   %+5.1f %%   %.4f    %4.1f N @50 m/s'
              % (a, cz, d, cz_e, (cz_e/cz-1)*100, cx+dcx, dcx*0.5*RHO*2500*S))
    cz_max = max(cz + CZD*(-(cm_pp + cn*(cg-X_PP)/(C*1000.))/cmdx) for a, cz, cx, cm_pp, cn in POL)
    v_s = math.sqrt(2*mg/1000.*G/(RHO*S*cz_max))
    print('    Cz max equilibre %.3f -> decrochage %.0f km/h' % (cz_max, v_s*3.6))

print('\n=== 5. virage soutenu, traînee de trim comprise ===')
import bisect
def cx_equil(cz_t, cg):
    """Cx equilibre interpole a Cz equilibre donne."""
    cmdx = cmd(cg) ; pts = []
    for a, cz, cx, cm_pp, cn in POL:
        cm_cg = cm_pp + cn*(cg - X_PP)/(C*1000.)
        d = -cm_cg/cmdx
        pts.append((cz + CZD*d, cx + K_TRIM*d*d, d))
    pts.sort()
    if cz_t <= pts[0][0] or cz_t >= pts[-1][0]: return None
    for i in range(len(pts)-1):
        if pts[i][0] <= cz_t <= pts[i+1][0]:
            f = (cz_t-pts[i][0])/(pts[i+1][0]-pts[i][0])
            return pts[i][1]+f*(pts[i+1][1]-pts[i][1]), pts[i][2]+f*(pts[i+1][2]-pts[i][2])
for cg, mg, lab, T in ((1262.8, 10208., 'selle pleine', POUSSEE),
                       (1235.3, 13521., 'tout plein', POUSSEE)):
    print('  --- %s, %.1f kg, poussee %.0f N ---' % (lab, mg/1000., T))
    for vkmh in (108., 130., 160., 180.):
        V = vkmh/3.6 ; q = 0.5*RHO*V*V*S ; W = mg/1000.*G
        best = None
        n = 1.0
        while n < 8.0:
            cz = n*W/q
            r = cx_equil(cz, cg)
            if r and r[0]*q <= T: best = (n, r[0], r[1], V*V/(G*math.sqrt(max(n*n-1,1e-6))))
            n += 0.01
        if best:
            print('    %5.0f km/h : %.2f g soutenu, elevon %.1f deg, rayon %.0f m'
                  % (vkmh, best[0], best[2], best[3]))
        else:
            print('    %5.0f km/h : hors domaine' % vkmh)
