#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Oscillation d incidence (short period) avec les Iyy mesures."""
import numpy as np, math
S, C, G, RHO = 0.878, 0.7196, 9.80665, 1.225
CZA = 2.98          # 0,052/deg, mesure sur la polaire propre 0-12 deg
CMQ = -1.20         # NON mesure : estimation pour un delta de cet allongement
FOYER = 1306.6
ETATS = [(0.,  10208., 1262.8, 1.5639), (50., 11865., 1246.5, 1.9035*0+1.5965),
         (100.,13521., 1234.1, 1.6290)]
print('=== oscillation d incidence, Iyy mesures (Cmq = %.2f, NON mesure) ===' % CMQ)
print('  aile    masse    CG     marge    V        f_sp    zeta_sp   1/2 ampl')
for fill, m_g, x_cg, Iyy in ETATS:
    marge = (FOYER-x_cg)/(C*1000.)
    cma = -CZA*marge
    for vk in (90., 130., 180.):
        V = vk/3.6 ; q = 0.5*RHO*V*V ; m = m_g/1000.
        Ma = q*S*C*cma/Iyy
        Mq = q*S*C*(C/(2*V))*CMQ/Iyy
        Za = -q*S*CZA/(m*V)
        A = np.array([[Za, 1.0],[Ma + Mq*Za, Mq]])
        w = np.linalg.eigvals(A)
        wn = abs(w[0]) ; z = -w[0].real/wn
        th = math.log(2)/abs(w[0].real)
        print('  %3.0f %%  %6.0f g  %6.1f  %5.2f %%  %3.0f km/h  %.2f Hz   %.2f      %.2f s'
              % (fill, m_g, x_cg, marge*100, vk, wn/(2*math.pi), z, th))
