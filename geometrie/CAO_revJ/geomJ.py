#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Geometrie de la revision J, nettoyee pour la fabrication.

Reprend geomE (forme externe de la revision E2) en lui appliquant les ecarts
de la revision J : aile remontee a z -20, anhedral 6 deg. Expose en plus les
conduits, le tube de poussee, les longerons et les stations de structure.
Unites : millimetres, degres.
"""
import sys, math
# --- chemins resolus par rapport au depot (voir GIT.md) ---
import os as _os
_ICI = _os.path.dirname(_os.path.abspath(__file__))
_GEO = _os.path.dirname(_ICI)   # dossier geometrie/
sys.path.insert(0, _GEO)
import geomE as _g

# ── ecarts rev J sur la forme externe ──
_g.Z_ROOT = -20.0
_g.ANH    = 6.0

from geomE import (FUSE, fuse_at, section_poly, canopy_at, CANOPY, CANOPY_GLASS_END,
                   LE_AX, TE_X, C_ROOT_AX, C_TIP, Y_TIP, TAN_S, le_x, chord, wz,
                   LERX_APEX, LERX_Y, LEN, N_SECT, FIN_X_ROOT, FIN_C_ROOT, FIN_C_TIP,
                   FIN_H, FIN_CANT, FIN_SWEEP, FIN_Y_ROOT, FIN_Z0, FIN_TAPER,
                   fin_root, SWEEP, HINGE, ELEVONS)

# ── stations et cotes maitresses ──
X_LIP     = 648.0     # plan de levre caret
X_INLET   = 700.0
X_BRANCH1 = 1210.0    # fin des branches
X_MERGE1  = 1300.0    # fin de la fusion ovale -> rond
X_FACE    = 1375.0    # face compresseur
X_FW      = 1368.0    # pare-feu
X_JET     = 1610.0    # plan de jet
X_EXIT    = 2000.0
R_FACE    = 41.0      # O82
R_JET     = 26.0      # O52
R_SHIELD  = 52.0      # ecran ceramique O104
DUCT_R    = 29.0      # alesage de branche O58
CARET_A, CARET_B, CARET_N = 29.6, 33.8, 4.0
X_ROUND   = 860.0
SKIN_FUS  = 2.0       # epaisseur de peau de fuselage retenue
SKIN_AILE = 1.6       # epaisseur de peau d'aile (drapage mixte, zone interne)

DUCT_PATH = [(640.0, 101.0, -52.0), (700.0, 104.0, -51.0), (770.0, 100.0, -48.0),
             (840.0,  92.0, -43.0), (910.0,  80.0, -36.0), (980.0,  66.0, -28.0),
             (1050.0, 53.0, -20.0), (1110.0, 42.0, -12.0), (1160.0, 33.0, -5.0),
             (X_BRANCH1, 29.0, -2.0)]
TUBE_OUT = [(X_JET, 29.0), (1700.0, 29.2), (1850.0, 29.4), (2000.0, 29.5)]

def _lerp(tab, x, i=1):
    if x <= tab[0][0]: return tab[0][i]
    if x >= tab[-1][0]: return tab[-1][i]
    for k in range(len(tab)-1):
        if tab[k][0] <= x <= tab[k+1][0]:
            t = (x - tab[k][0])/(tab[k+1][0] - tab[k][0])
            return tab[k][i] + t*(tab[k+1][i] - tab[k][i])
    return tab[-1][i]

def duct_axis(x):
    """Axe du conduit droit : (y, z) en mm."""
    return _lerp(DUCT_PATH, x, 1), _lerp(DUCT_PATH, x, 2)

def duct_bore_r(x):
    """Rayon equivalent de l'alesage de branche (section ronde au-dela de X_ROUND)."""
    if x >= X_ROUND: return DUCT_R
    t = max(0.0, (x - X_LIP)/(X_ROUND - X_LIP))
    return CARET_A + (DUCT_R - CARET_A)*t

def duct_section(x, n=48, wall=0.0):
    """Contour de section d'une branche droite, centre sur son axe. Superellipse
    caret a l'avant, cercle a l'arriere."""
    t = min(1.0, max(0.0, (x - X_LIP)/(X_ROUND - X_LIP)))
    a = CARET_A + (DUCT_R - CARET_A)*t + wall
    b = CARET_B + (DUCT_R - CARET_B)*t + wall
    e = CARET_N + (2.0 - CARET_N)*t
    pts = []
    for i in range(n):
        th = 2*math.pi*i/n
        c, s = math.cos(th), math.sin(th)
        pts.append((a*math.copysign(abs(c)**(2.0/e), c),
                    b*math.copysign(abs(s)**(2.0/e), s)))
    return pts

def trunk_r(x):
    """Rayon du fut unique, de la fusion a la face compresseur."""
    if x <= X_BRANCH1: return None
    if x >= X_MERGE1:  return R_FACE
    t = (x - X_BRANCH1)/(X_MERGE1 - X_BRANCH1)
    a2 = 2*math.pi*DUCT_R**2                       # aire constante pendant la fusion
    return math.sqrt(a2/math.pi)*(1-t) + R_FACE*t

def tube_r(x):
    """Rayon exterieur du tube de poussee."""
    return _lerp(TUBE_OUT, x)

# ── aile ──
def wing_le(y):
    y = abs(y)
    return LERX_APEX + (le_x(LERX_Y) - LERX_APEX)*(y/LERX_Y) if y < LERX_Y else le_x(y)
def wing_chord(y):  return TE_X - wing_le(y)
def wing_t(y):      return 0.09 if abs(y) >= LERX_Y else 0.09*(0.55 + 0.45*abs(y)/LERX_Y)
def naca_half(t, s):
    s = min(max(s, 0.0), 1.0)
    return 5*t*(0.2969*math.sqrt(s) - 0.1260*s - 0.3516*s*s + 0.2843*s**3 - 0.1036*s**4)
def wing_profile(y, n=90):
    """Profil d'aile a l'envergure y, en coordonnees (x, z) absolues."""
    xl, c, t, zc = wing_le(y), wing_chord(y), wing_t(y), wz(y)
    up = [(xl + c*(i/n), zc + naca_half(t, i/n)*c) for i in range(n+1)]
    lo = [(xl + c*(i/n), zc - naca_half(t, i/n)*c) for i in range(n, -1, -1)]
    return up + lo[1:-1]

X_SPAR_AV = lambda y: 1150.0 + (1666.0-1150.0)*(abs(y)-110.0)/590.0
X_SPAR_AR = lambda y: wing_le(y) + HINGE*(TE_X - wing_le(y))
Y_SIDE, Y_WT_IN, Y_WT_OUT = 110.0, 118.0, 340.0

# ── stations de structure (x0, x1, nom) ──
CADRES = [(330.0, 338.0, 'F1'), (700.0, 708.0, 'F2'), (1136.0, 1144.0, 'F3'),
          (1364.0, 1372.0, 'pare-feu'), (1583.0, 1591.0, 'F5'), (1756.0, 1764.0, 'F6')]
CAISSON = dict(x0=1150.0, x1=1364.0, dy=220.0, z_sup=50.0, z_inf=-52.0,
               y_ame=102.0, t_pont=10.0, t_ame=10.0)
POUTRE_DER = dict(x0=1480.0, x1=1800.0, y=90.0, t=14.0, zc=22.0, dz=134.0)
VF = dict(x0=1720.0, c=240.0, h=95.0, y=40.0, cant=35.0, z0=-42.0)   # derives ventrales
