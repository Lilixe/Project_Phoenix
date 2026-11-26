#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Modes de l'aile et vitesse critique de flottement (methode k, Theodorsen)."""
import numpy as np, math
from geom import *
from sect import DRAPAGES, props, inertie_ea
RHO_AIR = 1.225e-9        # kg/mm3
Y0, Y1, N = 110.0, 700.0, 80
YS = np.linspace(Y0, Y1, N+1) ; DY = YS[1]-YS[0]

def modes(d, ff, x_ea_rat):
    m  = np.array([props(y, d, ff)['m'] for y in YS])                 # kg/mm
    EI = np.array([props(y, d, ff)['EI'] for y in YS])                # N.mm2
    GJ = np.array([props(y, d, ff)['GJ'] for y in YS])
    Ia = np.array([inertie_ea(y, d, x_ea_rat, ff)[0] for y in YS])    # kg.mm2/mm
    # --- flexion : encastre-libre, differences finies sur w ---
    n = N
    K = np.zeros((n, n)) ; M = np.zeros((n, n))
    for i in range(n):
        M[i, i] = m[i+1]*DY
    for i in range(n):            # energie de courbure sur les noeuds internes
        for j, cj in ((i-1, 1.0), (i, -2.0), (i+1, 1.0)):
            pass
    # assemblage par elements de poutre d'Euler (2 ddl/noeud : w, w')
    ne = n ; ndof = 2*ne
    Kb = np.zeros((ndof, ndof)) ; Mb = np.zeros((ndof, ndof))
    for e in range(ne):
        L = DY ; ei = 0.5*(EI[e]+EI[e+1]) ; mu = 0.5*(m[e]+m[e+1])
        ke = ei/L**3*np.array([[12,6*L,-12,6*L],[6*L,4*L*L,-6*L,2*L*L],
                               [-12,-6*L,12,-6*L],[6*L,2*L*L,-6*L,4*L*L]])
        me = mu*L/420*np.array([[156,22*L,54,-13*L],[22*L,4*L*L,13*L,-3*L*L],
                                [54,13*L,156,-22*L],[-13*L,-3*L*L,-22*L,4*L*L]])
        g = [2*e-2, 2*e-1, 2*e, 2*e+1]
        for a in range(4):
            for b_ in range(4):
                if g[a] >= 0 and g[b_] >= 0:
                    Kb[g[a], g[b_]] += ke[a, b_] ; Mb[g[a], g[b_]] += me[a, b_]
    w2 = np.linalg.eigvals(np.linalg.solve(Mb, Kb))
    f_bend = np.sqrt(np.sort(w2[w2.real > 0].real))*31.6228/(2*math.pi)   # Hz
    # --- torsion : barre en torsion, elements lineaires ---
    Kt = np.zeros((n, n)) ; Mt = np.zeros((n, n))
    for e in range(n):
        L = DY ; gj = 0.5*(GJ[e]+GJ[e+1]) ; ia = 0.5*(Ia[e]+Ia[e+1])
        ke = gj/L*np.array([[1.,-1.],[-1.,1.]]) ; me = ia*L/6*np.array([[2.,1.],[1.,2.]])
        g = [e-1, e]
        for a in range(2):
            for b_ in range(2):
                if g[a] >= 0 and g[b_] >= 0:
                    Kt[g[a], g[b_]] += ke[a, b_] ; Mt[g[a], g[b_]] += me[a, b_]
    w2t = np.linalg.eigvals(np.linalg.solve(Mt, Kt))
    f_tors = np.sqrt(np.sort(w2t[w2t.real > 0].real))*31.6228/(2*math.pi)
    return f_bend, f_tors, m, Ia

def theodorsen(k):
    return 1 - 0.165/(1 - 0.0455j/k) - 0.335/(1 - 0.3j/k)

def flottement(d, ff, x_ea_rat, y_ref=552.5, verbose=False):
    f_b, f_t, m_arr, Ia_arr = modes(d, ff, x_ea_rat)
    wh, wa = 2*math.pi*f_b[0], 2*math.pi*f_t[0]        # rad/s
    Ia, p = inertie_ea(y_ref, d, x_ea_rat, ff)
    s = p['sec'] ; c = s['c'] ; b = c/2.0/1000.         # demi-corde, m
    mm = p['m']*1000.                                  # kg/m
    Iaa = Ia*1e-3                                      # kg.m2/m
    x_al = (p['x_cg'] - x_ea_rat*c)/1000./b
    a   = (x_ea_rat*c - 0.5*c)/1000./b
    mu  = mm/(math.pi*1.225*b*b)
    ra2 = Iaa/(mm*b*b)
    sig = wh/wa
    if verbose:
        print('    station y %.0f : corde %.0f mm, b %.3f m, m %.3f kg/m, mu %.1f' % (y_ref, c, b, mm, mu))
        print('    x_alpha %+.3f (CG %.1f %%c, AE %.1f %%c), r_alpha2 %.3f, a %+.3f'
              % (x_al, p['x_cg']/c*100, x_ea_rat*100, ra2, a))
        print('    f_flexion %.1f Hz, f_torsion %.1f Hz, sigma %.3f' % (f_b[0], f_t[0], sig))
    prev = None ; Vf = None
    for k in np.concatenate([np.arange(3.0, 0.3, -0.01), np.arange(0.3, 0.004, -0.0005)]):
        Ck = theodorsen(k)
        Lh = 1 - 2j*Ck/k
        La = 0.5 - (1 + 2*Ck)*1j/k - 2*Ck/k**2
        Mh = 0.5
        Ma = 3/8. - 1j/k
        e = a + 0.5
        # det( [A11 + B11*lam , A12] , [A21 , A22 + B22*lam] ) = 0, lam = (wa/w)^2
        A11, B11 = mu + Lh,                      -mu*sig**2
        A12      = mu*x_al + La - e*Lh
        A21      = mu*x_al + Mh - e*Lh
        A22, B22 = mu*ra2 + Ma - e*(La+Mh) + e*e*Lh, -mu*ra2
        qa = B11*B22 ; qb = A11*B22 + A22*B11 ; qc = A11*A22 - A12*A21
        for lam in np.roots([qa, qb, qc]):
            if lam.real <= 0: continue
            g = lam.imag/lam.real
            w = wa/math.sqrt(lam.real) ; V = w*b/k
            if prev is not None and 50. < V < 400.:
                for (gp, Vp, kp) in prev:
                    if gp < 0 <= g or (gp <= 0 < g):
                        Vi = Vp + (Vp-V)*0  # interpolation lineaire en g
                        f = -gp/(g-gp) if (g-gp) != 0 else 0
                        Vf = Vp + f*(V-Vp)
                        return Vf, f_b[0], f_t[0], x_al, mu, ra2, p
            prev = [(g, V, k)]
    return Vf, f_b[0], f_t[0], x_al, mu, ra2, p
