#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bilan aeroelastique de l'aile Phoenix : flottement flexion-torsion, divergence,
et flottement d'elevon. V_max de reference 104 m/s, marge demandee 1,2 V_max = 125 m/s."""
import math, numpy as np
from geom import *
from sect import DRAPAGES, props, inertie_ea
import flutter, kmethod
V_MAX, MARGE = 104.0, 1.20
Y_REF = 552.5

def cas(nom_d, ff, x_ea):
    d = DRAPAGES[nom_d]
    fb, ft, _, _ = flutter.modes(d, ff, x_ea)
    Ia, p = inertie_ea(Y_REF, d, x_ea, ff)
    s = p['sec'] ; c = s['c'] ; b = c/2000.
    mm = p['m']*1000. ; I2 = Ia*1e-3
    x_al = (p['x_cg'] - x_ea*c)/1000./b
    a    = (x_ea*c - 0.5*c)/1000./b
    mu   = mm/(math.pi*1.225*b*b) ; ra2 = I2/(mm*b*b)
    wa   = 2*math.pi*ft[0] ; sig = fb[0]/ft[0]
    best, _ = kmethod.vitesse_flottement(mu, ra2, x_al, a, sig, wa, b)
    return dict(fb=fb[0], ft=ft[0], x_cg=p['x_cg']/c*100, x_al=x_al, mu=mu, ra2=ra2,
                Vf=(best[0] if best else None), ffl=(best[1] if best else None))

print('='*78)
print(' 1. FLOTTEMENT FLEXION-TORSION  (axe elastique a 35 % de corde)')
print('='*78)
print('  drapage         remplissage  f_flex  f_tors   CG %c  x_alpha    V_flot   f_flot   V/Vmax')
for nom in DRAPAGES:
    for ff, lab in ((0.0, 'vide'), (1.0, 'plein')):
        r = cas(nom, ff, 0.35)
        print('  %-14s %-11s %5.0f Hz %5.0f Hz  %4.1f %%  %+.3f   %6.0f m/s %5.0f Hz  %5.1f'
              % (nom, lab, r['fb'], r['ft'], r['x_cg'], r['x_al'],
                 r['Vf'] or -1, r['ffl'] or -1, (r['Vf'] or 0)/V_MAX))

print('\n' + '='*78)
print(' 2. SENSIBILITE A LA POSITION DE L AXE ELASTIQUE  (drapage D1 minimum, vide)')
print('='*78)
print('  axe elastique   CG %c   x_alpha   f_tors    V_flot    V/Vmax   verdict')
for xe in (0.28, 0.32, 0.35, 0.40, 0.45, 0.50):
    r = cas('D1 minimum', 0.0, xe)
    v = r['Vf'] or 0
    verd = 'OK' if v > MARGE*V_MAX else 'INSUFFISANT'
    print('  %5.1f %% de corde  %4.1f %%  %+.3f   %5.0f Hz  %6.0f m/s  %5.1f    %s'
          % (xe*100, r['x_cg'], r['x_al'], r['ft'], v, v/V_MAX, verd))

print('\n' + '='*78)
print(' 3. DIVERGENCE EN TORSION')
print('='*78)
d = DRAPAGES['D1 minimum']
GJ_r = props(Y_SIDE+0.5, d, 0.0)['GJ']*1e-6          # N.m2
L = (Y_TIP-Y_SIDE)/1000. ; c_m = 0.0
for i in range(590): c_m += chord(110.5+i)/590/1000.
e = (0.35-0.25)*c_m                                   # bras AE - foyer de section
CLA_2D = 2*math.pi
q_div = math.pi**2*GJ_r/(4*L*L*CLA_2D*c_m*e*L)
V_div = math.sqrt(2*q_div/1.225)
print('  GJ emplanture %.0f N.m2, corde moyenne %.0f mm, bras AE-foyer %.0f mm' % (GJ_r, c_m*1000, e*1000))
print('  V divergence, aile DROITE equivalente : %.0f m/s  (%.1f x Vmax)' % (V_div, V_div/V_MAX))
print('  Avec 50 deg de fleche arriere la divergence est repoussee a l infini :')
print('  la flexion vrille le profil a piquer (wash-out), ce qui est le sens stabilisant.')

print('\n' + '='*78)
print(' 4. ELEVON : LE POSTE REELLEMENT CONTRAIGNANT')
print('='*78)
SEGS = [('interne', 130.0, 300.0), ('externe', 310.0, 686.0)]
Gt, Et, ms_f = __import__('sect').peau(DRAPAGES['D2 standard'])
for nm, y0, y1 in SEGS:
    m_tot = I_d = S_e = ce_m = 0.0 ; n = 200
    for i in range(n):
        y = y0 + (y1-y0)*(i+0.5)/n ; dy = (y1-y0)/n
        c = chord(y) ; ce = c*(1.0-HINGE)
        dm = ms_f*2*ce*1.05*dy                        # kg
        m_tot += dm ; I_d += dm*(ce/1000.)**2/3.0     # kg.m2, bande uniforme / charniere
        S_e += ce*dy*1e-6 ; ce_m += ce/n/1000.
    print('\n  --- segment %s (y %.0f-%.0f) ---' % (nm, y0, y1))
    print('    masse %.0f g, S_e %.4f m2, corde moyenne %.0f mm, I_charniere %.2e kg.m2'
          % (m_tot*1000, S_e, ce_m*1000, I_d))
    q = 0.5*1.225*V_MAX**2
    K_aero = 0.50*q*S_e*ce_m                          # |Ch_delta| ~ 0,5 /rad, volet simple
    print('    raideur AERODYNAMIQUE de charniere a %.0f m/s : %.1f N.m/rad' % (V_MAX, K_aero))
    for K_s, lab in ((57., 'servo mou, 1 N.m/deg'), (115., 'servo 2 N.m/deg'),
                     (230., 'servo 4 N.m/deg + biellette rigide')):
        K = K_s
        f_d = 1/(2*math.pi)*math.sqrt(K/I_d)
        print('      %-34s K %5.0f N.m/rad -> f_elevon %5.0f Hz, K/K_aero %4.1f'
              % (lab, K, f_d, K/K_aero))
    # jeu : amplitude de battement libre admissible
    print('    jeu admissible : < 0,5 deg total au bord de fuite du volet')

print('\n' + '='*78)
print(' 5. PERTE D AUTORITE PAR COMPLIANCE DU CIRCUIT (ce qui dimensionne vraiment)')
print('='*78)
print('  Le braquage obtenu vaut delta_cmd / (1 + K_aero/K_servo).')
print('  segment   K_aero@104   servo 1 N.m/deg   2 N.m/deg   4 N.m/deg')
for nm, y0, y1 in SEGS:
    S_e = ce_m = 0.0 ; n = 200
    for i in range(n):
        y = y0 + (y1-y0)*(i+0.5)/n ; dy = (y1-y0)/n
        ce = chord(y)*(1.0-HINGE) ; S_e += ce*dy*1e-6 ; ce_m += ce/n/1000.
    Ka = 0.50*0.5*1.225*V_MAX**2*S_e*ce_m
    out = []
    for K in (57., 115., 230.):
        out.append('  -%4.0f %%     ' % (100*(1 - 1/(1+Ka/K))))
    print('  %-9s %6.1f N.m/rad %s' % (nm, Ka, ''.join(out)))

print('\n' + '='*78)
print(' 6. MASSE DES DRAPAGES : ce que le verdict permet d economiser')
print('='*78)
print('  drapage          panneau vide   2 panneaux   ecart vs D2')
ref = None
for nom, d in DRAPAGES.items():
    tot = sum(props(110.5+i, d, 0.0)['m'] for i in range(590))*1000
    if nom.startswith('D2'): ref = tot
for nom, d in DRAPAGES.items():
    tot = sum(props(110.5+i, d, 0.0)['m'] for i in range(590))*1000
    print('  %-15s  %6.0f g       %6.0f g     %+6.0f g' % (nom, tot, 2*tot, 2*(tot-ref)))
