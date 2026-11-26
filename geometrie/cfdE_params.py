# -*- coding: utf-8 -*-
"""Parametres partages entre cfdE.py et ouvertures.py (rev E / K-142G4)."""
import math
MDOT_AIR = 0.322
MDOT_JET = 0.3293
T_JET    = 1023.15
V_JET    = 434.7
X_LIP, X_INLET = 670.0, 700.0
X_FACE, X_JET, X_FW = 1375.0, 1610.0, 1368.0
X_TUBE0, X_EXIT = 1635.0, 1996.0
R_FACE, R_JET, R_SHIELD = 41.0, 26.0, 52.0
DUCT_R, BELL_R = 29.0, 33.7
CHEEK_R0, CHEEK_R1 = 38.0, 35.0
X_BLEND0, X_BLEND1 = 900.0, 1150.0
LIP_SWEEP, SKIN, X_MERGE0 = 28.0, 3.0, 1200.0
DUCT_PATH = [(760.0,128.0,8.0),(820.0,124.0,7.5),(890.0,112.0,6.5),(960.0,92.0,5.0),
             (1040.0,66.0,3.0),(1120.0,40.0,1.5),(1180.0,20.0,0.5),(1200.0,6.0,0.0)]
TUBE_OUT = [(1635.0,56.0),(1840.0,56.0),(1890.0,52.0),(1940.0,48.5),(2000.0,46.0)]
TUBE_IN  = [(x, r-2.0) for x, r in TUBE_OUT]
VENTS = [('dorsale_d1','top',1400.0,1530.0,28.0,78.0,0.663),
         ('dorsale_g1','top',1400.0,1530.0,-78.0,-28.0,0.663),
         ('ventrale1','bottom',1420.0,1550.0,-35.0,35.0,0.672)]
def lerp(tab, x):
    if x <= tab[0][0]: return tab[0][1:]
    for i in range(len(tab)-1):
        if tab[i][0] <= x <= tab[i+1][0]:
            f = (x-tab[i][0])/(tab[i+1][0]-tab[i][0])
            return tuple(a+f*(b-a) for a, b in zip(tab[i][1:], tab[i+1][1:]))
    return tab[-1][1:]
def duct_axis(x):
    if x < DUCT_PATH[0][0]:
        (x0,y0,z0),(x1,y1,z1) = DUCT_PATH[0], DUCT_PATH[1]
        f = (x-x0)/(x1-x0); return y0+f*(y1-y0), z0+f*(z1-z0)
    return lerp(DUCT_PATH, x)
def duct_bore_r(x):
    if x >= 790.0: return DUCT_R
    s = (790.0-max(x, X_LIP-12.0))/(790.0-(X_LIP-12.0))
    return DUCT_R + (BELL_R-DUCT_R)*(s**1.6)
