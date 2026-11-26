#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Revision J — fiche de conditions limites, format CL_ecoulement_interne_revD.json."""
import os, sys, json, math
# --- chemins resolus par rapport au depot (voir GIT.md) ---
import os as _os
_ICI = _os.path.dirname(_os.path.abspath(__file__))
_GEO = _os.path.dirname(_ICI)   # dossier geometrie/
sys.path.insert(0, _GEO)
import numpy as np
VARF = sys.argv[1] if len(sys.argv) > 1 else 'directe'
from cfdE_params import *                      # MDOT_*, X_*, R_*, DUCT_R, SKIN, VENTS...
from geomE import fuse_at, N_SECT

# ─── geometrie de la revision J ───
DUCT_PATH = [(640.0, 101.0, -52.0), (700.0, 104.0, -51.0), (770.0, 100.0, -48.0),
             (840.0, 92.0, -43.0), (910.0, 80.0, -36.0), (980.0, 66.0, -28.0),
             (1050.0, 53.0, -20.0), (1110.0, 42.0, -12.0), (1160.0, 33.0, -5.0),
             (1210.0, 29.0, -2.0)]
CARET_A, CARET_B, X_ROUND = 29.6, 33.8, 860.0
X_LIP_C, LAM_P, LAM_V = 648.0, 50.0, 18.0
SC_H, SC_DEG, SC_T = 14.0, 9.0, 2.0

if VARF == 'directe':
    TUBE_OUT = [(X_JET, 29.0), (1700.0, 29.2), (1850.0, 29.4), (2000.0, 29.5)]
    TUBE_IN  = [(x, r - 3.0) for x, r in TUBE_OUT]

def _lerp(tab, x):
    if x <= tab[0][0]: return tab[0][1:]
    for i in range(len(tab) - 1):
        if tab[i][0] <= x <= tab[i + 1][0]:
            f = (x - tab[i][0]) / (tab[i + 1][0] - tab[i][0])
            return tuple(a + f * (b - a) for a, b in zip(tab[i][1:], tab[i + 1][1:]))
    return tab[-1][1:]

def duct_axis(x):
    if x < DUCT_PATH[0][0]:
        (x0, y0, z0), (x1, y1, z1) = DUCT_PATH[0], DUCT_PATH[1]
        f = (x - x0) / (x1 - x0)
        return y0 + f * (y1 - y0), z0 + f * (z1 - z0)
    return _lerp(DUCT_PATH, x)

def caret_t(x):
    return min(max((x - 620.0) / (X_ROUND - 620.0), 0.0), 1.0)

def duct_bore_r(x):
    """Rayon equivalent de la branche : la bouche caret se referme sur Ø58."""
    t = caret_t(x)
    a = CARET_A + (DUCT_R - CARET_A) * t
    b = CARET_B + (DUCT_R - CARET_B) * t
    return math.sqrt(a * b)

OUT = _os.path.join(_GEO, 'jet_revJ_CFD')
_os.makedirs(OUT, exist_ok=True)
A = json.load(open(os.path.join(OUT, '_airesJ.json')))

R, CP, PAMB, TAMB, RHO0 = 287.0, 1150.0, 101325.0, 288.15, 1.225
A_JET = math.pi * R_JET ** 2
f = lambda V: (PAMB / (R * (T_JET - V * V / (2 * CP)))) * A_JET * 1e-6 * V - MDOT_JET
lo, hi = 50.0, 700.0
for _ in range(200):
    mid = 0.5 * (lo + hi)
    if f(mid) < 0: lo = mid
    else: hi = mid
V_J = 0.5 * (lo + hi)
T_ST = T_JET - V_J * V_J / (2 * CP)
RHO_J = PAMB / (R * T_ST)
MACH = V_J / math.sqrt(1.33 * R * T_ST)

A_FACE = math.pi * R_FACE ** 2
V_FACE = MDOT_AIR / (RHO0 * A_FACE * 1e-6)

def duct_total_area(x):
    return 2 * math.pi * duct_bore_r(x) ** 2 if x < 1210.0 else math.pi * R_FACE ** 2

sections = []
for x in (700, 760, 830, 900, 980, 1060, 1140, 1180, 1210, 1260, 1300, 1370):
    ar = duct_total_area(x)
    sections.append(dict(x=x, aire_mm2=round(ar, 1),
                         v_m_s=round(MDOT_AIR / (RHO0 * ar * 1e-6), 1)))

ouies = []
for nm, sd, x0, x1, y0, y1, fr in VENTS:
    brut = (x1 - x0) * (y1 - y0)
    ouies.append(dict(nom=nm, face=sd, x_mm=[x0, x1], y_mm=[y0, y1],
                      aire_brute_mm2=round(brut, 1), passage_libre_grille=fr,
                      largeur_cfd_mm=round((y1 - y0) * fr, 2),
                      aire_efficace_cfd_mm2=round(brut * fr, 1),
                      ecope=dict(hauteur_mm=SC_H, dos_deg=SC_DEG, paroi_mm=SC_T,
                                 x_bouche_mm=x0 - 14.0,
                                 aire_bouche_mm2=A.get('bouche_ecope_' + nm, 0.0),
                                 surface_de_mesure='bouche_ecope_%s' % nm),
                      surface_de_mesure='vent_%s (jet_revJ_CFD_ouvertures.stl)' % nm))

# jeu reel entre le bord interieur de l'alesage et la peau, a la hauteur de bouche
def skin_y(x, z):
    w, zb, zt, zc = fuse_at(x)
    s = (z - zb) / (zc - zb) if z < zc else (z - zt) / (zc - zt)
    s = min(max(s, 0.0), 1.0)
    return w * s ** (1.0 / N_SECT)

jeu = {}
for x in (640, 680, 720, 780, 840):
    ya, za = duct_axis(x)
    t = caret_t(x)
    a = CARET_A + (DUCT_R - CARET_A) * t
    jeu['x%d' % x] = round((ya - a) - skin_y(x, za), 1)

D = {
 "repere": "x nez->tuyere, y droite, z haut, mm ; z=0 sur l'axe turbine",
 "revision": ("J = revision I (fusion progressive a aire constante + tuyere directe) avec "
              "ENTREE ENTIEREMENT PLAQUEE et AILE REMONTEE. L'axe de conduit passe de y 135 "
              "a y 101 a la levre : le bord interieur de l'alesage est 2 mm DANS la peau, "
              "la paroi interieure de la bouche est le flanc lui-meme. L'aile monte de 37 mm "
              "a l'emplanture (racine z -57 -> -20) et l'anhedral passe de 4 a 6 deg pour "
              "compenser le dieder effectif d'une aile d'epaule. Ecopes d'ouie legeres de "
              "14 mm ajoutees. Temoin : revision H mesuree a -64,4 N d'effort net."),
 "regime": "KingTech K-142G4, regime maximal, atmosphere standard niveau mer",
 "turbine": {"modele": "KingTech K-142G4", "poussee_nominale_N": 140,
             "masse_g": 1300, "diametre_mm": 92, "longueur_mm": 235,
             "conso_g_min": 440, "EGT_max_C": 750},
 "admission": {
   "mdot_air_kg_s": MDOT_AIR, "patch": "engine_face", "x_mm": X_FACE,
   "aire_mm2": round(A_FACE, 1), "diametre_mm": round(2 * R_FACE, 1),
   "rho_kg_m3": RHO0, "vitesse_moyenne_m_s": round(V_FACE, 1),
   "type": "sortie du domaine a debit massique impose (flowRateOutletVelocity, valeur negative en entree de turbine)",
   "T_amb_K": TAMB, "p_amb_Pa": PAMB,
   "aires_entrees_mm2": [A['inlet_d'], A['inlet_g']],
   "tube_de_capture_a_50ms_mm2": round(MDOT_AIR / (RHO0 * 50) * 1e6, 1),
   "rapport_de_debit_a_50ms": round((MDOT_AIR / (RHO0 * 50) * 1e6 / 2) / A['inlet_d'], 2),
   "sections": sections},
 "jet": {
   "patch": "jet_inlet", "x_mm": X_JET, "aire_mm2": round(A_JET, 1),
   "diametre_mm": round(2 * R_JET, 1), "mdot_gaz_kg_s": round(MDOT_JET, 4),
   "mdot_carburant_kg_s": round(440 / 60 / 1000, 5),
   "vitesse_m_s": round(V_J, 1), "T_totale_K": round(T_JET, 1), "T_totale_C": 750.0,
   "T_statique_K": round(T_ST, 1), "rho_kg_m3": round(RHO_J, 4), "mach": round(MACH, 2),
   "poussee_brute_momentum_N": round(MDOT_JET * V_J, 1),
   "type": "entree a vitesse uniforme axiale + temperature ; p statique de sortie supposee ambiante (jet subsonique)",
   "note": ("disque strictement identique a celui des revisions H et I (Ø52 a x 1610) : "
            "les trois calculs sont soustractibles")},
 "carenage_entree": {
   "style": "entree caret type F-22, capot 3,5 mm, SANS diverter (bouche plaquee)",
   "demi_largeur_bouche_mm": CARET_A, "demi_hauteur_bouche_mm": CARET_B,
   "jeu_bord_interieur_peau_mm": jeu,
   "note_jeu": ("negatif = alesage dans la peau. En revision H le meme jeu valait +36 a "
                "+45 mm : le capot flottait au-dessus du flanc et faisait saillie de 72 mm. "
                "Consequence assumee de la mise a plat : la couche limite de flanc "
                "(13,8 mm a x 700) est integralement avalee, comme en revision D."),
   "x_levre_mm": X_LIP_C, "fleche_plan_deg": LAM_P, "fleche_profil_deg": LAM_V,
   "aire_bouche_ouverte_mm2": A['inlet_d'],
   "aire_bouche_geometrique_mm2": 3409.0,
   "axe_a_la_levre_y_mm": round(duct_axis(640.0)[0], 1),
   "saillie_capot_mm": 39.0},
 "aile": {"z_emplanture_mm": -20.0, "anhedral_deg": 6.0,
          "rappel_revision_H": {"z_emplanture_mm": -57.0, "anhedral_deg": 4.0},
          "note": ("remontee de 37 mm a l'emplanture et de 12 mm au saumon. L'anhedral "
                   "passe a 6 deg pour compenser le dieder effectif d'une aile d'epaule "
                   "(+1,5 deg equivalent, ESTIME) : treillis Cl_beta -0,0144 contre -0,0114 "
                   "en revision H, zeta 0,108 contre 0,115 pour un critere de 0,08. "
                   "Un cas en derapage est necessaire pour trancher cette estimation.")},
 "air_secondaire": {
   "patch": "aucun (resultat du calcul)",
   "annulaire_entree_echappement": {
     "x_mm": [X_JET + 6, X_TUBE0], "aire_mm2": A.get('annulaire_secondaire', 0.0),
     "ouvert": False},
   "sortie_baie_culot": {"x_mm": 1994.0, "aire_mm2": A['sortie_baie'],
                         "surface_de_mesure": "sortie_baie"},
   "ouies": ouies,
   "aire_brute_totale_mm2": round(sum(o['aire_brute_mm2'] for o in ouies), 1),
   "aire_efficace_totale_mm2": round(sum(o['aire_efficace_cfd_mm2'] for o in ouies), 1),
   "mode_grille": ("equiv ; ECOPES LEGERES de 14 mm au-dessus de chaque fente (dos a 9 deg, "
                   "paroi 2 mm). La rev G avait des hottes de 26 mm : +151 Pa mais x13 d'air "
                   "avale au culot et x3 de peau chaude, donc defavorable SOUS EJECTEUR ou le "
                   "debit de baie est impose par l'entrainement. Avec la tuyere directe il n'y "
                   "a plus d'entrainement : le debit est mu par l'ecart de pression "
                   "ouies-culot, et la recuperation d'entree redevient le levier."),
   "sections_passage_compartiment_mm2": [
     dict(x=int(k.split('x')[1]), aire_mm2=v) for k, v in sorted(A.items())
     if k.startswith('gaine_x')],
   "hypotheses": ("ecran thermique plein (cylindre Ø104) de x 1368 a 1616 ; tube de poussee "
                  "double paroi ; cadres, berceaux et poutres de derive non modelises dans la "
                  "baie ; paroi lisse, air ambiant")},
 "sortie_tuyau": {"patch": "sortie_tuyau (plan x = 1990)", "aire_mm2": A['sortie_tuyau']},
 "veine_chaude": {"sections": [dict(x=1700, aire_mm2=A['veine_x1700']),
                               dict(x=1900, aire_mm2=A['veine_x1900'])],
   "profil_exterieur_tube": TUBE_OUT, "profil_interieur_tube": TUBE_IN,
   "note": ("TUYERE DIRECTE : plus de tube de melange ni d'ejecteur. Alesage Ø52 au plan de "
            "jet (x 1610), Ø53 au culot (x 2000), paroi 3 mm, longueur 390 mm. La baie ne "
            "debouche plus que par l'annulaire de culot. Terme non porte par le modele 1D : "
            "le frottement de ce tube vaut environ 11 N (L/D 7,5, f 0,02, pression dynamique "
            "de jet 34,9 kPa).")},
 "entrees_air": {"patches": ["inlet_d", "inlet_g"], "plan_x_mm": X_INLET,
   "aires_mm2": [A['inlet_d'], A['inlet_g']],
   "note": ("ces patches sont RABATTUS SUR LA PEAU la ou la section caret est masquee par le "
            "fuselage : l'aire donnee est l'aire reellement ouverte, pas la section "
            "geometrique de la bouche (3 409 mm2)."),
   "levre": "levre caret doublement rakee, 50 deg en plan (bord exterieur en avant) et 18 deg en profil (bord bas en avant)"},
 "cas_de_calcul_proposes": [
   {"alpha_deg": 0, "beta_deg": 0, "V_m_s": 50, "objet": "reference, comparable a rev H (-64,4 N) et rev I"},
   {"alpha_deg": 8, "beta_deg": 0, "V_m_s": 50, "objet": "distorsion en manoeuvre + debut de polaire"},
   {"alpha_deg": 14, "beta_deg": 0, "V_m_s": 50, "objet": "Cz maximal attendu de la rev D a 12-14 deg"},
   {"alpha_deg": 18, "beta_deg": 0, "V_m_s": 50, "objet": "dimensionnement du becquet : le Cz doit encore monter"},
   {"alpha_deg": 22, "beta_deg": 0, "V_m_s": 50, "objet": "dCm/dalpha ne doit pas devenir positif avant cette incidence"},
   {"alpha_deg": 8, "beta_deg": 8, "V_m_s": 50, "objet": "distorsion en derapage + Cl_beta reel (tranche l'estimation d'interference aile haute)"}],
}

D['variante'] = VARF
try:
    c = json.load(open(os.path.join(OUT, 'corpsJ_%s.json' % VARF)))
    D['controles'] = {"corps_valide": c['valide'],
                      "corps_volume_L": round(c['volume_cm3'] / 1000, 3),
                      "corps_aire_cm2": round(c['aire_cm2'], 1)}
except Exception:
    pass
p = os.path.join(OUT, 'CL_ecoulement_interne_revJ.json')
json.dump(D, open(p, 'w'), indent=1, ensure_ascii=False)
print('ecrit', os.path.basename(p))
print('\njet : V %.1f m/s  T_stat %.1f K  rho %.4f  Mach %.2f  poussee brute %.1f N'
      % (V_J, T_ST, RHO_J, MACH, MDOT_JET * V_J))
print('engine_face : Ø%.0f  %.0f mm2  %.1f m/s' % (2 * R_FACE, A_FACE, V_FACE))
print('bouches ouvertes : %.0f mm2/cote  rapport de debit a 50 m/s %.2f'
      % (A['inlet_d'], (MDOT_AIR / (RHO0 * 50) * 1e6 / 2) / A['inlet_d']))
print('jeu alesage/peau (negatif = plaque) :', jeu)
