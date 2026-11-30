#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Modes lateraux Phoenix avec Cn_beta MESURE a alpha 14 deg (et non extrapole)."""
import numpy as np, math
from lat import modes, CYB, S, B, G, RHO
Clp, Cnr, Clr, Cnp = -0.2195, -0.1000, +0.0325, -0.020
X_PP, C = 1191.5, 719.6
R = 57.2958
# ─── lois mesurees, trois incidences ───
MES = [(3.0, 0.157, -0.00021*R, +0.00289*R), (8.0, 0.403, -0.00058*R, +0.00160*R*1.0),
       (14.0, 0.677, -0.00106*R, +0.00193*R)]
MES[1] = (8.0, 0.403, -0.00058*R, 0.160)          # Cnb a 8 deg : valeur du doc, /rad
def interp(a, col):
    pts = [(m[0], m[col]) for m in MES]
    if a <= pts[0][0]: return pts[0][1] + (pts[1][1]-pts[0][1])*(a-pts[0][0])/(pts[1][0]-pts[0][0])
    for i in range(len(pts)-1):
        if pts[i][0] <= a <= pts[i+1][0]:
            f = (a-pts[i][0])/(pts[i+1][0]-pts[i][0])
            return pts[i][1] + f*(pts[i+1][1]-pts[i][1])
    return pts[-1][1] + (pts[-1][1]-pts[-2][1])*(a-pts[-1][0])/(pts[-1][0]-pts[-2][0])
POL_EQ = [(0.245,6.),(0.370,9.),(0.489,12.),(0.666,18.),(0.742,21.)]
def alpha_de(cz):
    if cz <= POL_EQ[0][0]: return POL_EQ[0][1]*cz/POL_EQ[0][0]
    for i in range(len(POL_EQ)-1):
        if POL_EQ[i][0] <= cz <= POL_EQ[i+1][0]:
            f=(cz-POL_EQ[i][0])/(POL_EQ[i+1][0]-POL_EQ[i][0])
            return POL_EQ[i][1]+f*(POL_EQ[i+1][1]-POL_EQ[i][1])
    return 21.
ETATS = [(0.,   9907., 1257.0, -10.6, 0.2890, 1.7923, 0.0254, 'cellules vides'),
         (50., 11564., 1240.7, -14.5, 0.3716, 1.9035, 0.0290, '50 %'),
         (100.,13220., 1228.3, -18.4, 0.4537, 2.0150, 0.0325, 'cellules pleines')]
print('=== Cn_beta : extrapole hier contre mesure ===')
print('  alpha   Cl_beta /rad   Cn_beta /rad   extrapolation d hier   ecart')
for a in (3., 8., 11., 14., 16.):
    cnb_mes = interp(a, 3) ; cnb_vieux = 0.166 + (0.160-0.166)*(a-3.)/5.
    print('   %4.1f      %+.4f        %+.4f           %+.4f          %+.0f %%'
          % (a, interp(a, 2), cnb_mes, cnb_vieux, (cnb_mes/cnb_vieux-1)*100))
print('\n=== modes lateraux corriges (drapage mixte, Cy_beta -0,693 mesure) ===')
for ff, m_g, x_cg, z_cg, Ixx, Izz, Ixz, lab in ETATS:
    print('  --- %s : %.2f kg, CG %.1f, Ixx %.4f ---' % (lab, m_g/1000., x_cg, Ixx))
    print('       V       Cz   alpha    Cl_beta   Cn_beta   zeta  1/2ampl |phi/b| spiral  tau')
    for vk in (72., 80., 90., 108., 130., 180.):
        V = vk/3.6 ; q = 0.5*RHO*V*V
        cz = (m_g/1000.*G)/(q*S)
        if cz > 0.78: print('      %3.0f km/h : sous le decrochage' % vk) ; continue
        a = alpha_de(cz)
        clb = interp(a, 2) + (-z_cg/1000.)*CYB/B
        cnb = interp(a, 3) + CYB*(x_cg-X_PP)/1000./B
        r = modes(V, m_g/1000., Ixx, Izz, Ixz, clb, cnb, Clp, Cnr, Clr, Cnp)
        flag = '  <-- sous 0,08' if r['zeta'] < 0.08 else ''
        print('    %4.0f km/h %.3f  %5.1f  %+.4f  %+.4f  %.3f  %.2f s   %.2f  %4.0f s%s %.3f s%s'
              % (vk, cz, a, clb, cnb, r['zeta'], r['t_half'], r['phi_beta'], r['spiral'],
                 ' ' if r['spiral_stable'] else '*', r['tau_roll'], flag))
