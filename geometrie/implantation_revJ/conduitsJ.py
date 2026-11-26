#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Revision J — conduits d'alimentation : bouches caret plaquees -> fusion a aire
constante -> fut O82 -> face compresseur. Tables partagees avec la CAO de CFD."""
import math

X_MOUTH, X_BRANCH1, X_MERGE1, X_FACE = 640.0, 1210.0, 1300.0, 1375.0
R_FACE = 41.0                       # O82 : 0,322 kg/s a 49,8 m/s
DUCT_R = 29.0
CARET_A, CARET_B, X_ROUND = 29.6, 33.8, 860.0
A_TRUNK = math.pi*R_FACE**2

PATH = [(640.0, 101.0, -52.0), (700.0, 104.0, -51.0), (770.0, 100.0, -48.0),
        (840.0, 92.0, -43.0), (910.0, 80.0, -36.0), (980.0, 66.0, -28.0),
        (1050.0, 53.0, -20.0), (1110.0, 42.0, -12.0), (1160.0, 33.0, -5.0),
        (1210.0, 29.0, -2.0)]

def _t(x): return min(max((x-620.0)/(X_ROUND-620.0), 0.0), 1.0)

def _lerp(tab, x):
    if x <= tab[0][0]: return tab[0][1:]
    for i in range(len(tab)-1):
        if tab[i][0] <= x <= tab[i+1][0]:
            f = (x-tab[i][0])/(tab[i+1][0]-tab[i][0])
            return tuple(a+f*(b-a) for a, b in zip(tab[i][1:], tab[i+1][1:]))
    return tab[-1][1:]

# (x, y_centre, z_centre, demi-axe y, demi-axe z) — branche droite
BRANCH = []
for x, y, z in PATH:
    t = _t(x)
    BRANCH.append((x, y, z,
                   CARET_A + (DUCT_R-CARET_A)*t,
                   CARET_B + (DUCT_R-CARET_B)*t))

# fusion : les deux branches se touchent a x 1210 (ovale 116 x 58) puis deviennent
# un cercle O82 a AIRE CONSTANTE sur 90 mm, puis 75 mm de tranquillisation
TRUNK = []
for k in range(5):
    t = k/4.0
    x = X_BRANCH1 + (X_MERGE1-X_BRANCH1)*t
    a = 2*DUCT_R + (R_FACE-2*DUCT_R)*t
    b = A_TRUNK/(math.pi*a)
    TRUNK.append((x, 0.0, -2.0+2.0*t, a, b))
TRUNK.append((X_FACE, 0.0, 0.0, R_FACE, R_FACE))

# tuyere directe (profil exterieur)
TUBE_PROF = [(1610.0, 29.0), (1700.0, 29.2), (1850.0, 29.4), (2000.0, 29.5)]

def duct_at(x, table):
    if x < table[0][0] or x > table[-1][0]: return None
    for i in range(len(table)-1):
        if table[i][0] <= x <= table[i+1][0]:
            t = (x-table[i][0])/(table[i+1][0]-table[i][0])
            t = 0.5-0.5*math.cos(math.pi*t)
            return tuple(a+(b-a)*t for a, b in zip(table[i][1:], table[i+1][1:]))

def duct_area(x, table):
    s = duct_at(x, table)
    return math.pi*s[2]*s[3] if s else 0.0

if __name__ == '__main__':
    for x in (640, 700, 790, 860, 980, 1110, 1210):
        print('x %4d : %5.2f cm2/cote  V a 0,161 kg/s = %4.1f m/s'
              % (x, duct_area(x, BRANCH)/100, 0.161/(1.225*duct_area(x, BRANCH)*1e-6)))
    print('fut O82 : %5.2f cm2   V a 0,322 kg/s = %4.1f m/s'
          % (A_TRUNK/100, 0.322/(1.225*A_TRUNK*1e-6)))
