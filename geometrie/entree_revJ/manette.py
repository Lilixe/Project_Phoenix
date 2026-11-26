#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Le debit varie avec la manette : refaire le tableau de piquer correctement."""
A_GEO, RHO = 3409e-6, 1.225
S_DC, I_DC = 0.403, -0.013
# regime : (fraction de regime, debit d'air kg/s, poussee brute N)  K-142G4
REG = [('plein gaz', 1.00, 0.322, 137.1), ('3/4', 0.85, 0.265, 103.0),
       ('mi-gaz', 0.60, 0.180, 58.0),     ('ralenti', 0.35, 0.095, 14.0)]
print('=== piquer vertical, cellules vides (97,2 N), selon la manette ===')
print('  manette     debit   V piquer   rapport  DC60*   derive b8  elevon   marge de pompage')
for lab, n, md, Fg in REG:
    T = Fg - md*0.0 - 24.0*(md/0.322)**2
    f = lambda V: 0.00758*V*V - (T - md*V) - 97.2
    lo, hi = 40., 400.
    for _ in range(200):
        mid = 0.5*(lo+hi)
        if f(mid) < 0: lo = mid
        else: hi = mid
    V = 0.5*(lo+hi)
    r = (md/2)/(RHO*V)/A_GEO
    dc = S_DC*(1-min(r, 1.2)) + I_DC
    mp = {1.00:'MINIMALE', 0.85:'faible', 0.60:'confortable', 0.35:'maximale'}[n]
    print('  %-10s %.3f  %4.0f m/s   %.3f   %.2f    %3.0f N.m   %2.0f kg.cm   %s'
          % (lab, md, V, r, dc, 61.1*(V/104.)**2, 21*(V/104.)**2, mp))
print('\n  * DC60 extrapole par la loi a deux points : indicatif, le classement seul est sur.')
print('  Reduire la manette AUGMENTE le debordement (moins de debit, meme bouche) donc DC60,')
print('  mais augmente bien davantage la marge de pompage. La distorsion ne devient')
print('  dangereuse que combinee a une marge de pompage faible, donc a pleine puissance.')
print('\n=== la case dangereuse du tableau ===')
for V, md, lab in ((104., 0.322, 'palier plein gaz a V max'), (147., 0.322, 'piquer plein gaz'),
                   (50., 0.322, 'palier plein gaz a 50 m/s'), (107., 0.095, 'piquer au ralenti')):
    r = (md/2)/(RHO*V)/A_GEO ; dc = S_DC*(1-min(r,1.2)) + I_DC
    print('  %-28s V %3.0f  debit %.3f  rapport %.3f  DC60 %.2f  puissance %s'
          % (lab, V, md, r, dc, 'MAX' if md > 0.3 else 'basse'))
