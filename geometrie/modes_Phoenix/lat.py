#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Modes laterodirectionnels Phoenix, avec les inerties MESUREES de l'implantation.
Les derivees d'amortissement (Clp, Cnr, Clr, Cnp) ne sont pas mesurees : elles sont
calibrees une fois pour reproduire les resultats publies au point de reference rev E,
puis gelees. Seules les inerties et la masse changent ensuite -> l'etude est une
sensibilite aux inerties, pas une nouvelle prediction absolue."""
import numpy as np
from scipy.optimize import fsolve

S, B, G, RHO = 0.878, 1.400, 9.80665, 1.225
CYB = -0.695                      # deduit du transport de Cnb (0,166 -> 0,1385 sur 55,4 mm)

def modes(V, m, Ixx, Izz, Ixz, Clb, Cnb, Clp, Cnr, Clr, Cnp):
    q  = 0.5*RHO*V*V ; qS = q*S ; qSb = qS*B ; k = B/(2*V)
    Yb = qS*CYB
    Lb, Lp, Lr = qSb*Clb, qSb*k*Clp, qSb*k*Clr
    Nb, Np, Nr = qSb*Cnb, qSb*k*Cnp, qSb*k*Cnr
    d = 1.0 - Ixz*Ixz/(Ixx*Izz)
    def pr(L, N): return ((L + (Ixz/Izz)*N)/(Ixx*d), (N + (Ixz/Ixx)*L)/(Izz*d))
    Lb_, Nb_ = pr(Lb, Nb) ; Lp_, Np_ = pr(Lp, Np) ; Lr_, Nr_ = pr(Lr, Nr)
    A = np.array([[Yb/(m*V), 0.0, -1.0, G/V],
                  [Lb_,      Lp_, Lr_,  0.0],
                  [Nb_,      Np_, Nr_,  0.0],
                  [0.0,      1.0, 0.0,  0.0]])
    w, v = np.linalg.eig(A)
    cx = [i for i in range(4) if abs(w[i].imag) > 1e-6]
    if len(cx) < 2: return None
    i = max(cx, key=lambda j: abs(w[j].imag))
    lam = w[i] ; wn = abs(lam) ; z = -lam.real/wn
    ev = v[:, i] ; phi_beta = abs(ev[3]/ev[0])
    re = sorted([w[j].real for j in range(4) if abs(w[j].imag) <= 1e-6])
    t_half = np.log(2)/abs(lam.real)
    spiral = np.log(2)/abs(re[-1]) if abs(re[-1]) > 1e-9 else 1e9
    tau_roll = 1.0/abs(re[0])
    return dict(zeta=z, wn=wn, t_half=t_half, phi_beta=phi_beta,
                spiral=spiral, tau_roll=tau_roll, spiral_stable=(re[-1] < 0))

# ─── calibration au point de reference : rev E en charge, 130 km/h ───
VREF, MREF = 130/3.6, 9.875
IREF = (0.2980, 1.7539, 0.0116)
CIBLE = dict(zeta=0.135, phi_beta=0.26, tau_roll=0.071)
def res(x):
    Clp, Cnr, Clr = x
    r = modes(VREF, MREF, *IREF, -0.0104, 0.1385, Clp, Cnr, Clr, -0.02)
    return [r['zeta']-CIBLE['zeta'], r['phi_beta']-CIBLE['phi_beta'],
            r['tau_roll']-CIBLE['tau_roll']]
Clp, Cnr, Clr = fsolve(res, [-0.158, -0.067, 0.05])
print('=== calibration des derivees d amortissement (non mesurees) ===')
print('  Clp %+.4f   Cnr %+.4f   Clr %+.4f   Cnp %+.3f (fixe)' % (Clp, Cnr, Clr, -0.02))
r = modes(VREF, MREF, *IREF, -0.0104, 0.1385, Clp, Cnr, Clr, -0.02)
print('  controle : zeta %.3f (cible 0,135), |phi/beta| %.2f (0,26), tau %.3f s (0,071)'
      % (r['zeta'], r['phi_beta'], r['tau_roll']))
print('  spiral %.0f s, frequence %.2f Hz' % (r['spiral'], r['wn']/(2*np.pi)))
np.save('/tmp/claude-0/derivees.npy', np.array([Clp, Cnr, Clr]))
