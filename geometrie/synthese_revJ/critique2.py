#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Point critique AVEC les inerties corrigees du drapage mixte (dIxx -0,0754)."""
import math
from lat import modes, CYB, S, B, G, RHO
from sweep2 import interp, alpha_de, Clp, Cnr, Clr, Cnp, X_PP
D_IXX, D_IZZ = -0.0754, -0.0886
CZMAX = {0.:0.742, 50.:0.700, 100.:0.669}
ETATS = [(0.,   9907., 1257.0, -10.6, 0.2890, 1.7923, 0.0254, 'cellules vides'),
         (50., 11564., 1241.1, -14.5, 0.3716, 1.9035, 0.0290, '50 %'),
         (100.,13220., 1229.2, -18.4, 0.4537, 2.0150, 0.0325, 'cellules pleines')]
def run(e, V, corr):
    ff, m_g, x_cg, z_cg, Ixx, Izz, Ixz, lab = e
    if corr: Ixx, Izz = Ixx+D_IXX, Izz+D_IZZ
    q = 0.5*RHO*V*V ; cz = (m_g/1000.*G)/(q*S) ; a = alpha_de(cz)
    clb = interp(a, 2) + (-z_cg/1000.)*CYB/B
    cnb = interp(a, 3) + CYB*(x_cg-X_PP)/1000./B
    return modes(V, m_g/1000., Ixx, Izz, Ixz, clb, cnb, Clp, Cnr, Clr, Cnp), a
print('='*74)
print(' EFFET DES INERTIES CORRIGEES (drapage mixte : Ixx -17 a -27 %)')
print('='*74)
for e in ETATS:
    Vs = math.sqrt(2*e[1]/1000.*G/(RHO*S*CZMAX[e[0]]))
    print('\n  %s : Vs %.0f km/h' % (e[7], Vs*3.6))
    print('     V/Vs    V      alpha    zeta (D2 -> mixte)   |phi/b| (D2 -> mixte)   verdict')
    for k in (1.2, 1.3, 1.4):
        r0, a = run(e, Vs*k, False) ; r1, _ = run(e, Vs*k, True)
        v = 'OK' if r1['zeta'] >= 0.08 else 'SOUS LE CRITERE'
        print('     %.1f   %3.0f km/h %5.1f    %.3f -> %.3f        %.2f -> %.2f         %s'
              % (k, Vs*k*3.6, a, r0['zeta'], r1['zeta'], r0['phi_beta'], r1['phi_beta'], v))
print('\n  tau de roulis a 130 km/h, cellules vides :')
for corr, lab in ((False,'D2'), (True,'mixte')):
    r, _ = run(ETATS[0], 130/3.6, corr)
    print('    %-6s tau %.3f s, zeta %.3f, |phi/beta| %.2f' % (lab, r['tau_roll'], r['zeta'], r['phi_beta']))
