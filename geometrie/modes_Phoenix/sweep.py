#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import numpy as np, math
from lat import modes, CYB, S, B, G, RHO
Clp, Cnr, Clr, Cnp = -0.2195, -0.1000, +0.0325, -0.020
X_PP = 1191.5 ; C = 719.6
# polaire equilibree selle pleine (Cz equilibre, alpha) depuis equil.py
POL_EQ = [(0.245,6.),(0.370,9.),(0.489,12.),(0.666,18.),(0.742,21.)]
def alpha_de(cz):
    if cz <= POL_EQ[0][0]: return POL_EQ[0][1]*cz/POL_EQ[0][0]
    for i in range(len(POL_EQ)-1):
        if POL_EQ[i][0] <= cz <= POL_EQ[i+1][0]:
            f=(cz-POL_EQ[i][0])/(POL_EQ[i+1][0]-POL_EQ[i][0])
            return POL_EQ[i][1]+f*(POL_EQ[i+1][1]-POL_EQ[i][1])
    return 21.
def cnb_brut(a):  return 0.166 + (0.160-0.166)*(a-3.)/5.
def derivees(cz, a, x_cg, z_cg):
    clb = 0.0015 - 0.0862*cz + (-z_cg/1000.)*CYB/B      # z_cg en mm, positif vers le haut
    cnb = cnb_brut(a) + CYB*(x_cg-X_PP)/1000./B
    return clb, cnb

ETATS = [(0.,  10208., 1258.9+3.9, -10.6, 0.2890, 1.7923, 0.0254),
         (25., 11036., 1250.4+3.6, -12.6, 0.3304, 1.8480, 0.0272),
         (50., 11865., 1243.1+3.4, -14.5, 0.3716, 1.9035, 0.0290),
         (75., 12693., 1236.8+3.1, -16.4, 0.4127, 1.9590, 0.0307),
         (100.,13521., 1231.2+2.9, -18.4, 0.4537, 2.0150, 0.0325)]

print('=== modes lateraux Phoenix, inerties MESUREES, derivees d amortissement calibrees ===')
print('   (ref. publiee : zeta 0,135  |phi/beta| 0,26  a 130 km/h, inerties rev E)\n')
for titre, zcorr in (('A. SANS la correction de z_cg (comme le doc du 08/11)', False),
                     ('B. AVEC la correction de z_cg sur Cl_beta', True)):
    print(titre)
    for fill, m_g, x_cg, z_cg, Ixx, Izz, Ixz in ETATS:
        print('  --- aile %3.0f %%  %.2f kg  CG %.1f  Ixx %.4f ---' % (fill, m_g/1000., x_cg, Ixx))
        print('       V       Cz    alpha     Clb       Cnb    zeta  1/2ampl  |phi/b|  spiral  tau_roul')
        for vk in (72., 90., 108., 130., 180.):
            V = vk/3.6 ; q = 0.5*RHO*V*V
            cz = (m_g/1000.*G)/(q*S)
            if cz > 0.80: print('       %3.0f km/h : sous la vitesse de decrochage' % vk) ; continue
            a = alpha_de(cz)
            clb, cnb = derivees(cz, a, x_cg, z_cg if zcorr else 0.0)
            r = modes(V, m_g/1000., Ixx, Izz, Ixz, clb, cnb, Clp, Cnr, Clr, Cnp)
            print('    %4.0f km/h  %.3f  %5.1f   %+.4f  %+.4f   %.3f   %.2f s    %.2f   %4.0f s%s  %.3f s'
                  % (vk, cz, a, clb, cnb, r['zeta'], r['t_half'], r['phi_beta'],
                     r['spiral'], ' ' if r['spiral_stable'] else '*', r['tau_roll']))
    print()
print('  * mode spiral divergent (T2 = temps de doublement)')
