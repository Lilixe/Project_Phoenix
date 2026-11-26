#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ce que le calcul adiabatique ne voit pas du tout : la turbine elle-meme.
Elle est une condition limite (deux disques), pas un corps. Estimation a la main."""
import math
SIG, T_B = 5.670e-8, 303.15
def bilan(nom, D, L, T_c, eps, h_cv):
    A = math.pi*D*L ; T = T_c+273.15
    ray = eps*SIG*(T**4 - T_B**4)*A
    cv  = h_cv*(T - T_B)*A
    print('  %-28s A %5.1f dm2  %4.0f C  ray %4.0f W  conv %4.0f W  total %4.0f W'
          % (nom, A*100, T_c, ray, cv, ray+cv))
    return ray+cv
print('=== compartiment avant : sources non modelisees ===')
t = 0.0
t += bilan('carter compresseur avant',  0.092, 0.120,  80., 0.4, 35.)
t += bilan('carter chambre/turbine',    0.092, 0.075, 300., 0.5, 40.)
t += bilan('section chaude de sortie',  0.092, 0.040, 650., 0.5, 50.)
print('  ---- compartiment avant : %.0f W' % t)
print('  + arriere (tube, calcule) 1946 W  ->  TOTAL AVION %.1f kW' % ((t+1946)/1000.))
dT = (t+1946)/(0.127*1005.)
print('  echauffement de l air de baie sur tout le trajet : %.0f K -> %.0f C' % (dT, 15+dT))

print('\n=== ecran thermique O104, x 1368-1616 : ce qu il encaisse ===')
A_ec = math.pi*0.104*0.248
q_recu = t*0.75/A_ec        # 75 % de la puissance avant intercepte par l ecran
for eps_ext, lab in ((0.9,'composite ou peinture mate'), (0.3,'alu brut'), (0.1,'alu poli')):
    for _ in range(1):
        T = 400.
        for _ in range(80):
            h_r = eps_ext*SIG*(T**2+T_B**2)*(T+T_B)
            T = T_B + q_recu/(45.+h_r)
        print('  face externe %-26s -> %3.0f C  (recoit %.1f kW/m2)'
              % (lab, T-273.15, q_recu/1000.))
