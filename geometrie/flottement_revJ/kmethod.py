#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Methode k (Theodorsen) propre : balayage en k, deux branches, recherche de g = 0."""
import numpy as np, math
def theod(k):
    return 1 - 0.165/(1 - 0.0455j/k) - 0.335/(1 - 0.3j/k)
def vg(mu, ra2, x_al, a, sig, wa, b, kmin=0.004, kmax=4.0, n=4000):
    ks = np.exp(np.linspace(math.log(kmax), math.log(kmin), n))
    out = []
    for k in ks:
        Ck = theod(k)
        Lh = 1 - 2j*Ck/k
        La = 0.5 - (1 + 2*Ck)*1j/k - 2*Ck/k**2
        Mh, Ma, e = 0.5, 3/8. - 1j/k, a + 0.5
        A11, B11 = mu + Lh, -mu*sig**2
        A12 = mu*x_al + La - e*Lh
        A21 = mu*x_al + Mh - e*Lh
        A22, B22 = mu*ra2 + Ma - e*(La+Mh) + e*e*Lh, -mu*ra2
        rts = np.roots([B11*B22, A11*B22 + A22*B11, A11*A22 - A12*A21])
        br = []
        for lam in rts:
            if lam.real <= 1e-9: br.append(None) ; continue
            w = wa/math.sqrt(lam.real)
            br.append((lam.imag/lam.real, w*b/k, w/(2*math.pi)))
        out.append((k, sorted([x for x in br if x], key=lambda t: t[2])))
    return out
def vitesse_flottement(mu, ra2, x_al, a, sig, wa, b):
    sc = vg(mu, ra2, x_al, a, sig, wa, b)
    best = None
    for i in range(1, len(sc)):
        for j in range(min(len(sc[i-1][1]), len(sc[i][1]))):
            g0, V0, f0 = sc[i-1][1][j] ; g1, V1, f1 = sc[i][1][j]
            if g0 < 0 <= g1 or g0 <= 0 < g1:
                t = -g0/(g1-g0) ; V = V0 + t*(V1-V0) ; f = f0 + t*(f1-f0)
                if V > 10 and (best is None or V < best[0]): best = (V, f, 'branche %d' % j)
    return best, sc
