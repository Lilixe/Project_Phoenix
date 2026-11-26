#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Point critique en Vs normalise, et dimensionnement du remede."""
import math
from lat import modes, CYB, S, B, G, RHO
from sweep2 import interp, alpha_de, Clp, Cnr, Clr, Cnp, X_PP
CZMAX = {0.:0.742, 50.:0.700, 100.:0.669}
ETATS = [(0.,   9907., 1257.0, -10.6, 0.2890, 1.7923, 0.0254, 'cellules vides'),
         (50., 11564., 1240.7, -14.5, 0.3716, 1.9035, 0.0290, '50 %'),
         (100.,13220., 1228.3, -18.4, 0.4537, 2.0150, 0.0325, 'cellules pleines')]
def etat(e, V, dCnr=0.0):
    ff, m_g, x_cg, z_cg, Ixx, Izz, Ixz, lab = e
    q = 0.5*RHO*V*V ; cz = (m_g/1000.*G)/(q*S) ; a = alpha_de(cz)
    clb = interp(a, 2) + (-z_cg/1000.)*CYB/B
    cnb = interp(a, 3) + CYB*(x_cg-X_PP)/1000./B
    return modes(V, m_g/1000., Ixx, Izz, Ixz, clb, cnb, Clp, Cnr+dCnr, Clr, Cnp), cz, a

print('='*76)
print(' POINT CRITIQUE, normalise en Vs  (critere zeta >= 0,08)')
print('='*76)
for e in ETATS:
    ff, m_g = e[0], e[1]
    Vs = math.sqrt(2*m_g/1000.*G/(RHO*S*CZMAX[ff]))
    print('\n  %s : Vs = %.0f km/h' % (e[7], Vs*3.6))
    print('     V/Vs    V        alpha    zeta    |phi/beta|   verdict')
    for k in (1.2, 1.3, 1.4, 1.5):
        r, cz, a = etat(e, Vs*k)
        v = 'OK' if r['zeta'] >= 0.08 else 'SOUS LE CRITERE'
        print('     %.1f   %3.0f km/h  %5.1f deg  %.3f     %.2f      %s'
              % (k, Vs*k*3.6, a, r['zeta'], r['phi_beta'], v))

print('\n' + '='*76)
print(' REMEDE : amortisseur de lacet (gyro), cas le plus defavorable')
print('='*76)
e = ETATS[2] ; Vs = math.sqrt(2*e[1]/1000.*G/(RHO*S*CZMAX[100.]))
print('  cellules pleines a 1,3 Vs = %.0f km/h' % (Vs*1.3*3.6))
for d in (0.0, -0.05, -0.10, -0.15, -0.20, -0.30):
    r, cz, a = etat(e, Vs*1.3, d)
    print('    dCnr %+.2f (Cnr total %+.3f) : zeta %.3f, 1/2 ampl %.2f s, |phi/beta| %.2f'
          % (d, Cnr+d, r['zeta'], r['t_half'], r['phi_beta']))
print('\n  Equivalent en surface de derive (effet sur Cn_beta seul) :')
for f in (1.0, 1.15, 1.30, 1.50):
    ff, m_g, x_cg, z_cg, Ixx, Izz, Ixz, lab = e
    V = Vs*1.3 ; q = 0.5*RHO*V*V ; cz = (m_g/1000.*G)/(q*S) ; a = alpha_de(cz)
    clb = interp(a, 2) + (-z_cg/1000.)*CYB/B
    cnb_base = interp(a, 3) + CYB*(x_cg-X_PP)/1000./B
    cnb = cnb_base + (f-1.0)*0.65*interp(a, 3)      # ~65 % de Cn_beta vient des derives
    r = modes(V, m_g/1000., Ixx, Izz, Ixz, clb, cnb, Clp, Cnr, Clr, Cnp)
    print('    derives x %.2f (%.1f dm2) : Cn_beta %+.4f -> zeta %.3f, |phi/beta| %.2f'
          % (f, 15.0*f, cnb, r['zeta'], r['phi_beta']))
