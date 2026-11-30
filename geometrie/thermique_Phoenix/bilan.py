#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bilan thermique Phoenix : ce que le calcul adiabatique ne donne pas.
Entrees = temperatures de paroi adiabatiques mesurees en CFD a 25 m/s."""
import math

SIG = 5.670e-8
# --- geometrie du tube de poussee ---
R_IN, R_OUT = 0.026, 0.0295          # alesage O52, paroi 3 mm
L_TOT = 0.390
R_SKIN_BASE = 0.0564                  # deduit de l'annulaire de culot 72,6 cm2
# --- gaz chaud ---
V_J, T_STAT, RHO_J, MACH = 416.3, 947.8, 0.3725, 0.69
T_TOT = 1023.15
MDOT_JET = 0.3293
# --- air de baie ---
MDOT_VENT = 0.127
T_AMB = 288.15
CP_AIR = 1005.0
A_ANN = 72.6e-4

print('=== 1. coherence du resultat CFD ===')
r = 0.72**(1/3.)
T_rec = T_STAT + r*(T_TOT - T_STAT)
print('  T recuperation paroi (Pr^1/3) : %.0f K = %.0f C' % (T_rec, T_rec-273.15))
print('  CFD paroi interieure max      : 702 C  -> %.0f K sous le plafond' % (T_rec-273.15-702))

print('\n=== 2. coefficient d echange cote gaz ===')
MU_G, K_G = 4.10e-5, 0.0660
Re_g = RHO_J*V_J*(2*R_IN)/MU_G
Nu_g = 0.023*Re_g**0.8*0.72**0.4
h_in = Nu_g*K_G/(2*R_IN)
print('  Re %.2e  Nu %.0f  h_in %.0f W/m2K' % (Re_g, Nu_g, h_in))

print('\n=== 3. cote baie (annulaire autour du tube) ===')
A_PASS = 100e-4
RHO_B, MU_B, K_B = 1.10, 2.20e-5, 0.0300
V_b = MDOT_VENT/(RHO_B*A_PASS)
DH = 2*(R_SKIN_BASE - R_OUT)
Re_b = RHO_B*V_b*DH/MU_B
Nu_b = 0.023*Re_b**0.8*0.70**0.4
h_cv = Nu_b*K_B/DH
print('  V baie %.1f m/s  Dh %.0f mm  Re %.2e  h_conv %.1f W/m2K' % (V_b, DH*1e3, Re_b, h_cv))

print('\n=== 4. bilan segment par segment (paroi simple, inox oxyde eps 0.6) ===')
EPS = 0.60
T_B = T_AMB + 15.0                    # air de baie, provisoire, reboucle plus bas
SEG = [(1590, 1700, 301.), (1700, 1800, 436.), (1800, 1900, 543.), (1900, 2000, 646.)]
tot_q = tot_rad = 0.0
rows = []
for x0, x1, t_aw_c in SEG:
    L = (x1-x0)/1000.
    A = 2*math.pi*R_OUT*L
    T_aw = t_aw_c + 273.15
    T_w = T_aw
    for _ in range(60):
        h_rad = EPS*SIG*(T_w**2 + T_B**2)*(T_w + T_B)
        h_out = h_cv + h_rad
        T_w = (h_in*T_aw + h_out*T_B)/(h_in + h_out)
    h_rad = EPS*SIG*(T_w**2 + T_B**2)*(T_w + T_B)
    h_out = h_cv + h_rad
    q = h_out*(T_w - T_B)
    rows.append((x0, x1, t_aw_c, T_w-273.15, q/1000., h_rad*(T_w-T_B)*A, q*A))
    tot_q += q*A ; tot_rad += h_rad*(T_w-T_B)*A
print('   x mm      T_aw   T_paroi_ext   flux       dont rayt   puissance')
for x0, x1, taw, tw, q, pr, p in rows:
    print('  %4d-%4d  %4.0f C   %5.0f C    %5.1f kW/m2   %4.0f W    %4.0f W'
          % (x0, x1, taw, tw, q, pr, p))
print('  ---- total %.0f W  dont %.0f W rayonnes, %.0f W convectes'
      % (tot_q, tot_rad, tot_q-tot_rad))
dT = tot_q/(MDOT_VENT*CP_AIR)
print('  echauffement de l air de baie : %.1f K  ->  baie a %.0f C'
      % (dT, T_AMB-273.15+dT))

print('\n=== 5. flux recu par une surface voisine (concentrique, cas majorant) ===')
T_w4 = rows[-1][3] + 273.15
h_rad4 = EPS*SIG*(T_w4**2 + T_B**2)*(T_w4 + T_B)
q_em = h_rad4*(T_w4 - T_B)
print('  tube arriere a %.0f C emet %.1f kW/m2' % (T_w4-273.15, q_em/1000.))
for d in (0.010, 0.020, 0.027, 0.040, 0.060):
    Rs = R_OUT + d
    q_r = q_em*R_OUT/Rs
    for h2, lab in ((2*h_cv, 'les 2 faces en baie'), (h_cv+80., 'face ext. au vent 25 m/s')):
        dTs = q_r/h2
        print('    d %2.0f mm : recoit %4.1f kW/m2 -> +%3.0f K = %3.0f C   (%s)'
              % (d*1e3, q_r/1000., dTs, T_AMB-273.15+15+dTs, lab))

print('\n=== 6. effet d un ecran reflechissant (feuille alu eps 0.05) ===')
for e_s in (0.90, 0.30, 0.05):
    F_direct = 1./(1./EPS + 1./e_s - 1.)
    R_ecran = (1./EPS + 1./0.05 - 1.) + (1./0.05 + 1./e_s - 1.)
    print('  surface eps %.2f : couplage direct %.3f | avec 1 ecran alu %.4f  -> division par %.0f'
          % (e_s, F_direct, 1./R_ecran, F_direct*R_ecran))

print('\n=== 7. dilatation du tube ===')
T_moy = sum(r[3] for r in rows)/len(rows) + 60.
for nom, a in (('inox 304/321', 17.3e-6), ('inox 310', 15.9e-6), ('titane', 8.6e-6)):
    print('  %-14s paroi moy %.0f C : allongement %.2f mm, diametre +%.2f mm'
          % (nom, T_moy, a*(T_moy-20)*L_TOT*1e3, a*(T_moy-20)*2*R_OUT*1e3))

print('\n=== 8. levre de culot : emprise du point chaud ===')
A_HOT = 3e-4
w = A_HOT/(2*math.pi*R_SKIN_BASE)
print('  3 cm2 a R %.1f mm = anneau de %.1f mm de large' % (R_SKIN_BASE*1e3, w*1e3))
for Lr, ep in ((0.015, 0.0003), (0.020, 0.0005), (0.025, 0.0005)):
    m = 2*math.pi*R_SKIN_BASE*Lr*ep*7900*1000
    print('  anneau inox %2.0f mm x %.1f mm : %.0f g' % (Lr*1e3, ep*1e3, m))
print('  epanouissement du jet a 7 deg : la peau a R %.1f mm est atteinte %.0f mm en aval'
      % (R_SKIN_BASE*1e3, (R_SKIN_BASE-R_OUT)/math.tan(math.radians(7))*1e3))

print('\n=== 9. cout en poussee du debit de baie ===')
V_ex = MDOT_VENT/(1.10*A_ANN)
print('  vitesse de sortie a l annulaire : %.1f m/s' % V_ex)
for V in (25., 50., 104.):
    print('  a %5.1f m/s : trainee de quantite de mouvement %.1f N' % (V, MDOT_VENT*(V-V_ex)))
print('  puissance a evacuer %.1f kW -> debit strictement necessaire pour +40 K : %.3f kg/s'
      % (tot_q/1000., tot_q/(CP_AIR*40.)))
