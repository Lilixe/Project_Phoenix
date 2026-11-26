#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Recalage du bilan thermique sur les donnees du modele : frottement mesure 9 N,
et confrontation avec l encadrement a la main 300-600 W/m2K."""
import math
SIG = 5.670e-8
V_J, T_ST, RHO_J, T_TOT, MDOT = 416.3, 947.8, 0.3725, 1023.15, 0.3293
CP_G, PR = 1150.0, 0.72
R_IN, R_OUT, L = 0.026, 0.0295, 0.390
A_IN  = 2*math.pi*R_IN*L
A_OUT = 2*math.pi*R_OUT*L
A_PATH = 2*math.pi*R_IN*(2.000-1.375)      # tout le trajet chaud depuis la face moteur
F_FROT = 9.0

print('=== 1. aires : lever l ambiguite ===')
print('  alesage du tube seul  (1610-2000) : %.4f m2' % A_IN)
print('  exterieur du tube                 : %.4f m2' % A_OUT)
print('  trajet chaud complet (1375-2000)  : %.4f m2   <- tes 0,10 m2' % A_PATH)

print('\n=== 2. Reynolds : pourquoi 2,0e5 et pas 2,7e5 ===')
def mu(T):  return 1.458e-6*T**1.5/(T+110.4)
def kair(T): return 1.5207e-11*T**3 - 4.8574e-8*T**2 + 1.0184e-4*T - 3.9333e-4
for T_ref, lab in ((T_ST, 'proprietes au coeur (paroi chaude, cas reel)'),
                   (0.5*(T_ST+423.15), 'proprietes au film, paroi a 150 C'),
                   (0.5*(T_ST+750.15), 'proprietes au film, paroi a 477 C')):
    Re = RHO_J*V_J*2*R_IN/mu(T_ref)
    Nu = 0.023*Re**0.8*PR**0.4
    h  = Nu*kair(T_ref)/(2*R_IN)
    print('  T_ref %4.0f K : mu %.2e  Re %.2e  Nu %3.0f  h %3.0f W/m2K   (%s)'
          % (T_ref, mu(T_ref), Re, Nu, h, lab))

print('\n=== 3. analogie de Reynolds sur les 9 N mesures ===')
q_dyn = 0.5*RHO_J*V_J**2
print('  pression dynamique de jet %.1f kPa' % (q_dyn/1000.))
for A, lab in ((A_IN, 'sur l alesage du tube'), (A_PATH, 'sur le trajet complet')):
    tau = F_FROT/A ; Cf = tau/q_dyn
    h_rey = (Cf/2.)*RHO_J*V_J*CP_G
    h_col = (Cf/2./PR**(2/3.))*RHO_J*V_J*CP_G
    print('  %-26s tau %5.1f Pa  Cf %.2e  ->  h %3.0f (Reynolds) / %3.0f (Colburn)'
          % (lab, tau, Cf, h_rey, h_col))

print('\n=== 4. ce que coute chaque objectif de temperature de paroi ===')
T_G = 450.+273.15
for T_w_c in (150., 250., 400., 557.):
    for h in (390., 480.):
        q = h*(T_G-(T_w_c+273.15))*A_PATH
        dT_air = q/(0.127*1005.)
        print('  paroi a %3.0f C, h %3.0f : %5.2f kW a evacuer -> air de baie +%3.0f K'
              % (T_w_c, h, q/1000., dT_air))
print('  capacite des ouies a +50 K : %.1f kW' % (0.127*1005*50/1000.))

print('\n=== 5. la double peau ventilee, par la masse ===')
for D, t, rho, nom in ((0.070, 0.0002, 7900, 'inox 0,2 mm'),
                       (0.070, 0.0005, 7900, 'inox 0,5 mm'),
                       (0.070, 0.0005, 4500, 'titane 0,5 mm')):
    print('  seconde peau O%.0f en %-14s : %3.0f g' % (D*1e3, nom, math.pi*D*L*t*rho*1000))
print('  pour memoire, le tube lui-meme en nomenclature : 150 g')

print('\n=== 6. isolation ceramique du tube, en alternative au garnissage ===')
for e, rho_i, k_i in ((0.004, 100., 0.08), (0.006, 100., 0.08), (0.010, 128., 0.09)):
    m = math.pi*(2*R_OUT+e)*L*e*rho_i*1000
    T_i = 740.+273.15
    T_B = 311.
    T_s = T_i
    for _ in range(200):
        h_r = 0.9*SIG*(T_s**2+T_B**2)*(T_s+T_B)
        T_s = (T_i*(k_i/e) + T_B*(43.6+h_r))/((k_i/e)+43.6+h_r)
    q = (k_i/e)*(T_i-T_s)*2*math.pi*(R_OUT+e/2)*L
    print('  %.0f mm de couverture ceramique : %3.0f g, face externe %3.0f C, fuite %.2f kW'
          % (e*1e3, m, T_s-273.15, q/1000.))

print('\n=== 7. pattes de tube : conduction vers la structure (3 x 1,5 x 20 x 60 mm inox) ===')
k_s, h_s = 16.0, 45.0
w, t_s, Ls = 0.020, 0.0015, 0.060
P, Ac = 2*(w+t_s), w*t_s
m_f = math.sqrt(h_s*P/(k_s*Ac))
th0 = 500.-38.
print('  m %.1f /m, mL %.2f, tanh %.4f' % (m_f, m_f*Ls, math.tanh(m_f*Ls)))
print('  pied de patte a %.0f C (structure a 38 C, tube a 500 C)'
      % (38 + th0/math.cosh(m_f*Ls)))
q1 = math.sqrt(h_s*P*k_s*Ac)*th0*math.tanh(m_f*Ls)
print('  puissance prise par patte %.1f W, pour 3 pattes %.0f W' % (q1, 3*q1))

print('\n=== 8. dilatation : un seul plan d appui (pattes a x 1657) ===')
for nom, a in (('inox 304/321', 17.3e-6), ('titane', 8.6e-6)):
    dT = 463.
    print('  %-14s : vers l arriere (343 mm) %.2f mm, vers l avant (67 mm) %.2f mm, diametre %.2f mm'
          % (nom, a*dT*0.343*1e3, a*dT*0.067*1e3, a*dT*2*R_OUT*1e3))
