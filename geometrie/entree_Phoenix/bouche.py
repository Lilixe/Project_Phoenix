#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Rapport de captation, distorsion, et domaine de vol de l'entree Phoenix."""
import math
MDOT, RHO = 0.322, 1.225          # kg/s total, kg/m3
A_GEO = 3409e-6                   # m2 par cote, section geometrique de bouche
A_OPEN = 3130e-6
# deux points mesures : (V, rapport de captation, DC60)
P1, P2 = (50., 0.74, 0.092), (104., 0.40, 0.229)
def captation(V, A=A_GEO): return (MDOT/2)/(RHO*V)/A
print('=== 1. controle du rapport de captation ===')
for V, r_mes, dc in (P1, P2):
    print('  %5.1f m/s : calcule %.3f (section geometrique), mesure %.2f  | DC60 %.3f'
          % (V, captation(V), r_mes, dc))
# loi DC60 = f(debordement)
s = (P2[2]-P1[2])/((1-P2[1])-(1-P1[1])) ; i = P1[2] - s*(1-P1[1])
print('\n=== 2. loi DC60 = %.3f x debordement %+.3f  (deux points, extrapolation prudente) ===' % (s, i))
print('    V       rapport   debordement   DC60 estime   pic (+2 sigma)   verdict')
for V in (40., 50., 60., 70., 80., 90., 104., 119., 147., 159.):
    r = captation(V) ; r = min(r, 1.2)
    dc = s*(1-r) + i
    pic = dc*(1 + 2*0.030/0.229)
    v = 'propre' if dc < 0.15 else ('limite' if dc < 0.25 else 'AU-DELA DU SEUIL 0,30' if pic > 0.30 else 'limite haute')
    etq = ''
    if abs(V-104) < 1: etq = '   <- V max palier'
    if abs(V-147) < 1: etq = '   <- piquer plein gaz'
    if abs(V-119) < 1: etq = '   <- piquer au ralenti'
    print('  %5.0f m/s   %.3f      %.3f        %.3f         %.3f      %s%s'
          % (V, r, 1-r, dc, pic, v, etq))
print('\n=== 3. ce que la mauvaise captation coute en performance (et non en moteur) ===')
dpt = 929.-581.
print('  perte de pression totale supplementaire : %.0f Pa' % dpt)
print('  penalite de poussee associee (dF/F ~ 1,2 dPt/Pt) : %.2f N sur 137,1 N brut'
      % (1.2*dpt/101325.*137.1))
print('  debordement a 104 m/s : %.1f cm2 par cote sur %.1f' % ((1-captation(104.))*A_GEO*1e4, A_GEO*1e4))
print('  traine additionnelle estimee (3 a 6 %% de la traine de captation 33,5 N) : 1 a 2 N')
print('  --> le probleme n est pas la poussee, c est ce qu on donne a avaler au compresseur.')
print('\n=== 4. vitesse de piquer selon la manette ===')
for T0, lab in ((113.1, 'plein gaz'), (40., 'mi-gaz'), (10., 'ralenti')):
    for m_g in (9907.,):
        W = m_g/1000.*9.80665
        f = lambda V: 0.00758*V*V - (T0 - 0.322*V*(1 if T0 > 50 else 0.6)) - W
        lo, hi = 50., 300.
        for _ in range(200):
            mid = 0.5*(lo+hi)
            if f(mid) < 0: lo = mid
            else: hi = mid
        V = 0.5*(lo+hi)
        print('  %-10s : %3.0f m/s = %3.0f km/h | derive a beta 8 deg %3.0f N.m | elevon %2.0f kg.cm | DC60 %.2f'
              % (lab, V, V*3.6, 61.1*(V/104.)**2, 21*(V/104.)**2, s*(1-min(captation(V),1.2))+i))
print('\n=== 5. levre interne : ce que vaut un rayon plus genereux ===')
print('  levre actuelle : bec de 10 mm, cloche interne de 3 mm, paroi 1 mm au bord.')
print('  a rapport de captation 0,40 le filet doit tourner de ~%.0f deg autour du bord.'
      % math.degrees(math.acos(min(1.0, captation(104.)**0.5))))
print('  une cloche portee a 6-8 mm cote fuselage est une modification INTERNE :')
print('  elle ne touche pas la ligne externe gelee, seulement l alesage.')
