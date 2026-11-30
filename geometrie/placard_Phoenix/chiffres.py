#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Consolidation des chiffres du placard : configuration Phoenix, drapage mixte."""
import math, sys
# --- chemins resolus par rapport au depot (voir GIT.md) ---
import os as _os
_ICI = _os.path.dirname(_os.path.abspath(__file__))
_GEO = _os.path.dirname(_ICI)   # dossier geometrie/
sys.path.insert(0, _os.path.join(_GEO, 'modes_Phoenix'))
S, C, MAC, FOYER, G, RHO = 0.878, 0.7196, 719.6, 1306.6, 9.80665, 1.225
POUSSEE_BASSE, POUSSEE_104 = 112.0, 79.5
# masses du modele voxelique (drapage D2) puis corrections
BASE = {'vide': (8794., 1260.4), 'selle': (10145., 1258.9), 'aile50': (11802., 1243.1),
        'plein': (13458., 1231.2)}
X_PANEL, D_LAYUP = 1454.0, -301.0        # drapage mixte : -301 g a x 1454
THERM = [(28., 1990.), (35., 1800.)]      # anneau de levre, garnissage reflechissant
CZMAX = {'vide': 0.750, 'selle': 0.742, 'aile50': 0.700, 'plein': 0.669}
print('=== masses, centrage, marge  (Phoenix, drapage mixte, ferrures thermiques) ===')
ETATS = {}
for k, (m0, cg0) in BASE.items():
    m, cg = m0, cg0
    cg = (m*cg + D_LAYUP*X_PANEL)/(m+D_LAYUP) ; m += D_LAYUP
    for dm, dx in THERM:
        cg = (m*cg + dm*dx)/(m+dm) ; m += dm
    marge = (FOYER-cg)/MAC*100
    Vs = math.sqrt(2*m/1000.*G/(RHO*S*CZMAX[k]))
    ETATS[k] = (m, cg, marge, Vs)
    print('  %-7s %6.0f g   CG %6.1f   marge %5.2f %%   n_lim(1000 N) %4.1f g   Vs %4.1f m/s = %3.0f km/h   1,4 Vs %3.0f km/h'
          % (k, m, cg, marge, 1000./(m/1000.*G), Vs, Vs*3.6, Vs*1.4*3.6))
print('  plancher de marge 5 %% : CG %.1f mm  ->  course restante %.1f mm (etat selle)'
      % (FOYER-0.05*MAC, FOYER-0.05*MAC-ETATS['selle'][1]))
print('\n=== performances ===')
for k, lab, aut in (('selle','selle pleine','3,1'), ('aile50','50 % cellules','6,8'), ('plein','cellules pleines','10,6')):
    m = ETATS[k][0]
    print('  %-17s %6.0f g  T/W %.2f  charge alaire %5.1f g/dm2  autonomie %s min'
          % (lab, m, POUSSEE_BASSE/(m/1000.*G), m/(S*100), aut))
print('\n=== vitesses ===')
print('  V max en palier, alpha 0 deg          : 105 m/s = 377 km/h  (excedent de poussee +1,9 N)')
m = ETATS['selle'][0]/1000.
for T0, lab in ((113.1, 'plein gaz'), (58.0-24*(0.180/0.322)**2, 'mi-gaz'), (14.0-24*(0.095/0.322)**2, 'ralenti')):
    md = {113.1:0.322}.get(T0, 0.180 if T0 > 20 else 0.095)
    f = lambda V: 0.00758*V*V - (T0 - md*V) - m*G
    lo, hi = 40., 400.
    for _ in range(200):
        mid = 0.5*(lo+hi)
        if f(mid) < 0: lo = mid
        else: hi = mid
    V = 0.5*(lo+hi)
    print('  piquer vertical, %-10s           : %3.0f m/s = %3.0f km/h' % (lab, V, V*3.6))
