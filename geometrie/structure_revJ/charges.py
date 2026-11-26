#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Revision J — calcul de charges et pre-dimensionnement structural."""
import math, sys
import numpy as np
# --- chemins resolus par rapport au depot (voir GIT.md) ---
import os as _os
_ICI = _os.path.dirname(_os.path.abspath(__file__))
_GEO = _os.path.dirname(_ICI)   # dossier geometrie/
sys.path.insert(0, _GEO)
import geomE as g
g.Z_ROOT, g.ANH = -20.0, 6.0
from geomE import le_x, TE_X, LERX_APEX, LERX_Y, Y_TIP, TAN_S

G = 9.81
S, B = 0.878, 1.400
Y_SIDE = 110.0                      # flanc de fuselage : emplanture structurale
N_LIM, K_ULT = None, 2.25

def chord(y):
    xl = LERX_APEX + (le_x(LERX_Y)-LERX_APEX)*(y/LERX_Y) if y < LERX_Y else le_x(y)
    return TE_X - xl
def trel(y):
    return 0.09 if y >= LERX_Y else 0.09*(0.55+0.45*y/LERX_Y)

Y = np.arange(0.0, Y_TIP+1e-9, 2.0)
C = np.array([chord(float(y)) for y in Y])
T = np.array([trel(float(y))*chord(float(y)) for y in Y])      # epaisseur max, mm

# ── repartition de portance : Schrenk (moyenne corde / ellipse) ──
ell = np.sqrt(np.maximum(0.0, 1.0-(Y/Y_TIP)**2))
w_c = C/np.trapezoid(C, Y)
w_e = ell/np.trapezoid(ell, Y)
w = 0.5*(w_c + w_e)                 # densite de portance normalisee (1/mm), demi-aile

def poutre(L_tot, m_aile_g, m_fuel_g, y_fuel=(118.0, 420.0)):
    """Effort tranchant et moment flechisseur, allegement d'inertie compris.
    L_tot : portance TOTALE (N) ; masses en g pour l'avion entier."""
    l = w*(L_tot/2.0)                                  # N/mm, demi-aile
    # inertie de la structure d'aile : proportionnelle a la corde
    n = L_tot/(M_TOT*G)
    wi = C/np.trapezoid(C, Y)
    l = l - wi*(m_aile_g/2000.0*G*n)
    # inertie du carburant d'aile : uniforme sur y_fuel
    if m_fuel_g > 0:
        mask = (Y >= y_fuel[0]) & (Y <= y_fuel[1])
        dens = mask/np.trapezoid(mask.astype(float), Y)
        l = l - dens*(m_fuel_g/2000.0*G*n)
    V = np.array([np.trapezoid(l[i:], Y[i:]) for i in range(len(Y))])          # N
    M = np.array([np.trapezoid(V[i:], Y[i:]) for i in range(len(Y))])/1000.0   # N.m
    return l, V, M

print('='*78)
print('CHOIX DU CAS DE DIMENSIONNEMENT')
print('='*78)
print("L'avion a deux masses tres differentes (10,0 kg cellules vides, 13,5 kg pleines).")
print("On dimensionne donc une CHARGE LIMITE EN NEWTONS, pas un facteur de charge :")
L_LIM = 1000.0
for m in (10.003, 11.730, 13.457):
    print('   %5.2f kg -> n limite = %.1f g' % (m, L_LIM/(m*G)))
print('\ncharge limite retenue : %.0f N   ultime (x%.2f) : %.0f N' % (L_LIM, K_ULT, L_LIM*K_ULT))

print('\n' + '='*78)
print('MOMENT A L\'EMPLANTURE STRUCTURALE (y = %.0f mm)' % Y_SIDE)
print('='*78)
i0 = int(Y_SIDE/2)
cases = [('cellules vides  (10,0 kg, 8,1 g)', 10.003, 1396.0, 0.0),
         ('cellules a 50 % (11,7 kg, 7,0 g)', 11.730, 1396.0, 1727.0),
         ('cellules pleines(13,5 kg, 6,1 g)', 13.457, 1396.0, 3454.0)]
worst = None
for lab, m, ma, mf in cases:
    M_TOT = m
    l, V, M = poutre(L_LIM, ma, mf)
    print('%-34s  V %6.1f N   M %6.1f N.m   (ultime %6.1f N.m)'
          % (lab, V[i0], M[i0], M[i0]*K_ULT))
    if worst is None or M[i0] > worst[1]: worst = (lab, M[i0], l, V, M)
print('\n-> cas critique : %s, M = %.1f N.m limite, %.1f N.m ultime'
      % (worst[0], worst[1], worst[1]*K_ULT))
print('   Le carburant d\'aile SOULAGE la flexion : a charge egale il retire %.0f %% du moment.'
      % (100*(1-poutre(L_LIM, 1396.0, 3454.0)[2][i0]/worst[1])))
M_TOT = 10.003
l, V, M = poutre(L_LIM, 1396.0, 0.0)
MU = M*K_ULT

print('\n' + '='*78)
print('LONGERON : le longeron droit actuel sort de l\'aile a y 420')
print('='*78)
for y in (110, 180, 300, 420, 500, 600):
    xl = LERX_APEX + (le_x(LERX_Y)-LERX_APEX)*(y/LERX_Y) if y < LERX_Y else le_x(y)
    s = (1269.0-xl)/chord(y)
    print('   y %3d : BA a x %6.1f, corde %6.1f -> longeron droit x 1269 a %5.1f %% de corde%s'
          % (y, xl, chord(y), 100*s, '   HORS AILE' if s < 0.02 else ''))
print('   -> il faut un longeron EN FLECHE. Trace retenu : 30 %% de corde (epaisseur maxi).')
def x_spar(y):
    xl = LERX_APEX + (le_x(LERX_Y)-LERX_APEX)*(y/LERX_Y) if y < LERX_Y else le_x(y)
    return xl + 0.30*chord(y)
print('      y   0 -> x %6.1f ;  y 200 -> x %6.1f ;  y 420 -> x %6.1f ;  y 700 -> x %6.1f'
      % (x_spar(0), x_spar(200), x_spar(420), x_spar(700)))

print('\n' + '='*78)
print('SEMELLES DE LONGERON (carbone UD, sigma admissible 500 MPa en compression)')
print('='*78)
SIG = 500.0
print('%6s %9s %9s %11s %12s %10s' % ('y', 'M ult', 'h dispo', 'section/sem.', 'largeur 25mm', 'plis UD 0,3'))
for y in (110, 200, 300, 420, 550, 650):
    i = int(y/2)
    h = trel(y)*chord(y) - 8.0
    A = MU[i]*1000/(SIG*h)                       # mm2 par semelle
    print('%5.0f  %8.1f  %8.1f mm %9.1f mm2 %10.2f mm %9.1f'
          % (y, MU[i], h, A, A/25.0, A/25.0/0.3))

print('\n' + '='*78)
print('CLE D\'AILE')
print('='*78)
M_key = MU[i0]        # la cle reprend le moment du PIED DE PANNEAU, pas celui de l'axe
print('La cle traverse le fuselage et relie les deux panneaux : elle voit le moment de')
print('pied de panneau (y %.0f), soit %.1f N.m ultime — et non le moment a l\'axe (%.1f).'
      % (Y_SIDE, M_key, MU[0]))
print('%-24s %9s %10s %9s' % ('tube', 'I mm4', 'sigma MPa', 'marge'))
for d, e, mat, slim in ((20, 2.0, 'acier 4130', 460), (25, 2.5, 'acier 4130', 460),
                        (25, 3.0, 'carbone UD', 600), (30, 3.0, 'carbone UD', 600)):
    I = math.pi*(d**4-(d-2*e)**4)/64
    sg = M_key*1000*(d/2)/I
    print('%-24s %9.0f %10.0f %8.2f' % ('O%d x %.1f  %s' % (d, e, mat), I, sg, slim/sg))

print('\n' + '='*78)
print('TORSION ET FLAMBAGE : ce qui dimensionne vraiment')
print('='*78)
c0 = chord(Y_SIDE)
T_root = (L_LIM/2)*0.10*(0.6)                       # bras 10 % de corde moyenne
A_enc = 0.60*0.30*c0*0.55*trel(Y_SIDE)*c0           # aire enfermee du caisson D, mm2
qsh = T_root*1000*K_ULT/(2*A_enc)
print('couple de torsion d\'emplanture %.1f N.m limite -> flux de cisaillement %.2f N/mm'
      % (T_root, qsh))
print('   peau verre 0,5 mm : tau = %.1f MPa  (admissible ~80)' % (qsh/0.5))
print('\nSemelles a 4 mm2 et peau a %.1f MPa : la FLEXION ET LA TORSION NE DIMENSIONNENT PAS.' % (qsh/0.5))
print('Ce qui dimensionne une aile de 68 mm d\'epaisseur aussi peu chargee, c\'est :')
print('   - le flambage local de la peau sandwich et le minimum de drapage ;')
print('   - l\'etancheite et la tenue de la vessie dans le caisson de BA ;')
print('   - la RIGIDITE, donc le flottement a %.0f m/s.' % 104)

print('\n' + '='*78)
print('DERIVES')
print('='*78)
q50 = 0.5*1.225*50**2
Y_TOT = 0.0958*q50*S
for V in (50.0, 70.0, 104.0):
    Yv = Y_TOT*(V/50.0)**2
    Yfin = 0.65*Yv/2                                # 65 % de l'effort porte par les derives
    print('   beta 8 deg a %5.1f m/s : effort total %5.0f N, par derive %4.0f N, '
          'moment de pied %5.1f N.m ultime' % (V, Yv, Yfin, Yfin*0.150*K_ULT))

print('\n' + '='*78)
print('ELEVONS ET SERVOS')
print('='*78)
S_E, C_E = 0.133, 0.110
for V in (50.0, 70.0, 104.0):
    qv = 0.5*1.225*V*V
    for dd in (8.0, 15.0):
        H = 0.6*math.radians(dd)*qv*S_E*C_E
        print('   %5.1f m/s, %4.1f deg : charniere %5.1f N.m au total -> %4.0f kg.cm par servo (4)'
              % (V, dd, H, H/4*10.2))

print('\n' + '='*78)
print('TRAIN')
print('='*78)
for m_land, lab in ((10.003, 'cellules vides'), (13.457, 'cellules pleines')):
    for VS in (1.5, 2.5):
        E = 0.5*m_land*VS**2
        F = E/0.040
        print('   %-17s taux de chute %.1f m/s : %4.1f J, %4.0f N sur 40 mm de course '
              '(%.0f N par jambe principale)' % (lab, VS, E, F, 0.4*F))
