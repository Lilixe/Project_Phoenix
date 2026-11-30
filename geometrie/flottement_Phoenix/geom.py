#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Geometrie de section de l'aile Phoenix et proprietes du caisson de torsion."""
import math
TE_X, Y_TIP, C_TIP, SWEEP = 1813.0, 700.0, 210.0, 50.0
TAN_S = math.tan(math.radians(SWEEP))
C_ROOT_AX = C_TIP + Y_TIP*TAN_S
LE_AX = TE_X - C_ROOT_AX
LERX_APEX, LERX_Y = LE_AX - 289.0, 180.0
Y_SIDE, HINGE, ANH, Z_ROOT = 110.0, 0.78, 6.0, -20.0

def le_x(y):     return LE_AX + abs(y)*TAN_S
def wing_le(y):  return LERX_APEX + (le_x(LERX_Y)-LERX_APEX)*(y/LERX_Y) if y < LERX_Y else le_x(y)
def chord(y):    return TE_X - wing_le(y)
def t_rat(y):    return 0.09 if y >= LERX_Y else 0.09*(0.55+0.45*y/LERX_Y)
def x_spar_av(y):return 1150.0 + (1666.0-1150.0)*(abs(y)-110.0)/590.0
def x_spar_ar(y):return wing_le(abs(y)) + HINGE*(TE_X - wing_le(abs(y)))
def naca_half(t, s):
    s = min(max(s, 0.0), 1.0)
    return 5*t*(0.2969*math.sqrt(s)-0.1260*s-0.3516*s*s+0.2843*s**3-0.1036*s**4)

def section(y):
    """Retourne la geometrie du caisson a l'envergure y (mm)."""
    c  = chord(y) ; t = t_rat(y) ; xl = wing_le(y)
    xa, xb = x_spar_av(y), x_spar_ar(y)
    sa = (xa-xl)/c ; sb = (xb-xl)/c
    ha = 2*naca_half(t, sa)*c           # hauteur du caisson au longeron avant
    hb = 2*naca_half(t, sb)*c           # au longeron arriere
    w  = xb - xa                        # largeur du caisson
    # aire de la cellule principale (trapeze) et perimetre de peau
    A_cell = 0.5*(ha+hb)*w
    # longueur de peau haute (= basse) entre les deux longerons, suivant le profil
    n = 40 ; s_len = 0.0 ; prev = None
    for i in range(n+1):
        s = sa + (sb-sa)*i/n
        p = (s*c, naca_half(t, s)*c)
        if prev: s_len += math.hypot(p[0]-prev[0], p[1]-prev[1])
        prev = p
    # cellule de bord d'attaque (D-box) : BA -> longeron avant
    A_nose = 0.0 ; n_len = 0.0 ; prev = None
    for i in range(n+1):
        s = sa*i/n
        p = (s*c, naca_half(t, s)*c)
        if prev:
            n_len += math.hypot(p[0]-prev[0], p[1]-prev[1])
            A_nose += 0.5*(prev[1]+p[1])*(p[0]-prev[0])*2
        prev = p
    return dict(y=y, c=c, xl=xl, xa=xa, xb=xb, sa=sa, sb=sb, ha=ha, hb=hb, w=w,
                A_cell=A_cell, s_len=s_len, A_nose=A_nose, n_len=n_len,
                t_max=2*naca_half(t, 0.30)*c)

if __name__ == '__main__':
    print('   y   corde  %BA_long  %BF_long  larg.  h_av  h_ar  e_max  A_cell  peau/2')
    for y in (110, 200, 300, 420, 550, 700):
        s = section(float(y))
        print('  %3d  %6.1f   %5.1f %%   %5.1f %%  %5.1f %5.1f %5.1f %6.1f %7.0f %7.1f'
              % (y, s['c'], s['sa']*100, s['sb']*100, s['w'], s['ha'], s['hb'],
                 s['t_max'], s['A_cell'], s['s_len']))
