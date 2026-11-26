#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Revision E / KingTech K-142G4 — geometrie CFD, au format des exports revision D.

Produit un corps UNIQUE et ferme, perce de tunnels :
  - admission : bouche ouverte (carenage type joue, levre en fleche inverse) -> disque
    plein engine_face a x 1375 ;
  - echappement : disque plein jet_inlet a x 1610 -> tube -> debouche au culot ;
  - baie moteur : ouies dans la peau -> baie -> annulaire du tube (variante ejecteur)
    et annulaire de culot.

Variantes : ejecteur (annulaire secondaire ouvert) | scelle (annulaire ferme).
Sorties : jet_revE_CFD_regions_<var>.stl (ASCII, solide 'corps'), .step,
          jet_revE_CFD_ouvertures.stl (surfaces de mesure nommees),
          CL_ecoulement_interne_revE.json
"""
import os, sys, math, json
# --- chemins resolus par rapport au depot (voir GIT.md) ---
import os as _os
_ICI = _os.path.dirname(_os.path.abspath(__file__))
_GEO = _os.path.dirname(_ICI)   # dossier geometrie/
sys.path.insert(0, _GEO)
import cadquery as cq
V = cq.Vector

from geomE import (FUSE, fuse_at, section_poly, canopy_at, CANOPY, CANOPY_GLASS_END,
                   LE_AX, TE_X, C_ROOT_AX, C_TIP, Y_TIP, TAN_S, le_x, chord, wz,
                   LERX_APEX, LERX_Y, LEN, N_SECT, FIN_X_ROOT, FIN_C_ROOT, FIN_C_TIP,
                   FIN_H, FIN_CANT, FIN_SWEEP, fin_root, VENT_FIN)

VAR = sys.argv[1] if len(sys.argv) > 1 else 'directe'
assert VAR in ('ejecteur', 'scelle', 'directe')
OUT = _os.path.join(_GEO, 'jet_revJE_CFD_elevons_8deg_releves')
_os.makedirs(OUT, exist_ok=True)
# ─────────────────────── parametres ───────────────────────
# turbine KingTech K-142G4 : 140 N, 1300 g, Ø92 x 235, conso 440 g/min, EGT 750 °C
MDOT_AIR = 0.322          # kg/s  (140 N / 434,7 m/s)
MDOT_JET = 0.322 + 0.0073 # kg/s  gaz = air + carburant (440 g/min)
T_JET    = 1023.15        # K     750 °C
V_JET    = 434.7          # m/s   vitesse de jet conservee
X_LIP    = 670.0          # (conserve pour les reperes)
X_LIP_C  = 648.0          # point de reference du plan de levre caret
X_BRANCH1 = 1210.0        # fin des branches : elles se touchent (axes a y +-29)
X_MERGE1  = 1300.0        # fin de la fusion ovale -> rond (75 mm de tranquillisation)
X_INLET  = 700.0          # plan de mesure inlet_d / inlet_g
X_FACE   = 1375.0         # engine_face  (= 1325 rev D + 50)
X_JET    = 1610.0         # jet_inlet, sortie du cone d'echappement (moteur 235 mm)
X_FW     = 1368.0         # pare-feu
X_TUBE0  = 1635.0
X_EXIT   = 1996.0
R_FACE   = 41.0           # Ø82 : 0,322 kg/s a 49,8 m/s
R_JET    = 26.0           # Ø52 : 0,329 kg/s a 434,7 m/s et 1023 K
R_SHIELD = 52.0           # ecran : Ø92 + 6 mm
DUCT_R   = 29.0           # alesage de branche Ø58 (2 x 2642 = 5284 ~ Ø82)
BELL_R   = 33.7           # alesage a la levre : 1,35 x la branche (marge au point fixe)
CHEEK_R0, CHEEK_R1 = 38.0, 35.0
X_BLEND0, X_BLEND1 = 900.0, 1150.0
LIP_SWEEP = 12.0          # fleche inverse de levre (28 deg en rev E1 : DC60 0,42)
SKIN     = 3.0
X_MERGE0 = 1200.0         # collecteur en Y -> conduit Ø82

# axe du conduit d'admission droit
# Entree type F-22 : bouche caret (parallelogramme) placee bas sur le flanc, sous
# l'arete laterale, avec un DIVERTER de 13 mm — la couche limite du flanc fait 13,8 mm
# a x 700 et etait integralement avalee jusqu'ici.
# Revision H : bouche plaquee (diverter ramene a 6 mm), descendue sous l'aile,
# et coude a virage avance pour que les branches arrivent PARALLELES au collecteur.
# Revision J : bouche ENTIEREMENT PLAQUEE. En revision H l'axe etait a y 135 a la
# levre alors que la peau, a la hauteur de la bouche (z -56), n'est qu'a y 73 : le
# bord interieur du capot passait a 43 mm du flanc et l'ensemble faisait saillie de
# 72 mm — d'ou l'aspect de nacelle rapportee. L'axe est ramene a y 101, ce qui place
# le bord interieur de l'alesage 2 mm DANS la peau : la paroi interieure de la bouche
# est desormais le flanc lui-meme, comme sur un F-22, et la saillie tombe a 39 mm.
# Effet de bord assume : la couche limite de flanc (13,8 mm a x 700) est integralement
# avalee, comme en revision D (qui sortait DC60 0,22).
# Benefice : le deport lateral a rattraper tombe de 106 a 75 mm, donc le coude se
# detend encore (pente maximale 11,3 deg contre 15,9 en revision H).
DUCT_PATH = [(640.0, 101.0, -52.0), (700.0, 104.0, -51.0), (770.0, 100.0, -48.0),
             (840.0, 92.0, -43.0), (910.0, 80.0, -36.0), (980.0, 66.0, -28.0),
             (1050.0, 53.0, -20.0), (1110.0, 42.0, -12.0), (1160.0, 33.0, -5.0),
             (X_BRANCH1, 29.0, -2.0)]
CARET_A, CARET_B, CARET_N = 29.6, 33.8, 4.0     # demi-largeur, demi-hauteur, exposant
# Revision J : +4 % sur les deux demi-axes. La bouche etant maintenant plaquee, 7 %
# de sa section est masquee par le flanc ; cet agrandissement restitue les
# 3 161 mm2 d'aire REELLEMENT ouverte, qui est la grandeur de dimensionnement.
CARET_CANT = 12.0                               # devers du flanc exterieur
X_ROUND = 860.0                                 # fin de la transition caret -> rond
LAM_P, LAM_V = 50.0, 18.0                       # fleches de levre : plan et profil

# tube de poussee (variante V2B : confinement de V2A, sortie Ø88 de V1P)
if VAR == 'directe':
    # tuyere directe : la section de sortie est adaptee au seul jet (0,329 kg/s).
    # Le tube de melange Ø112 disparait ; la baie se ventile par le culot.
    # La tuyere directe est un tube a section quasi constante, adaptee au SEUL jet :
    # alesage Ø52 au plan de jet (identique a la variante ejecteur, condition aux
    # limites rigoureusement comparable) puis Ø53 a la sortie. La version precedente
    # partait a x 1604 avec un alesage Ø57 : le plan de jet n'etait alors plus une face
    # du modele, et la seule face amont de la veine chaude faisait 2 545 mm2 au lieu de
    # 2 124 — 20 % de trop, donc un debit ou une vitesse de jet faux de 20 %.
    TUBE_OUT = [(X_JET, 29.0), (1700.0, 29.2), (1850.0, 29.4), (2000.0, 29.5)]
    TUBE_IN  = [(x, r - 3.0) for x, r in TUBE_OUT]
else:
    TUBE_OUT = [(1635.0, 56.0), (1840.0, 56.0), (1890.0, 52.0), (1940.0, 48.5), (2000.0, 46.0)]
    TUBE_IN  = [(x, r - 2.0) for x, r in TUBE_OUT]
X_TUBE_START = TUBE_OUT[0][0]

# ouies de ventilation : (nom, face, x0, x1, y_a, y_b, passage_libre)
VENTS = [('dorsale_d1', 'top',    1400.0, 1530.0,  28.0,  78.0, 0.663),
         ('dorsale_g1', 'top',    1400.0, 1530.0, -78.0, -28.0, 0.663),
         ('ventrale1',  'bottom', 1420.0, 1550.0, -35.0,  35.0, 0.672)]

def lerp(tab, x):
    if x <= tab[0][0]: return tab[0][1:]
    for i in range(len(tab) - 1):
        if tab[i][0] <= x <= tab[i + 1][0]:
            f = (x - tab[i][0]) / (tab[i + 1][0] - tab[i][0])
            return tuple(a + f * (b - a) for a, b in zip(tab[i][1:], tab[i + 1][1:]))
    return tab[-1][1:]

def duct_axis(x):
    """(y, z) de l'axe du conduit droit, prolonge en ligne droite en avant."""
    if x < DUCT_PATH[0][0]:
        (x0, y0, z0), (x1, y1, z1) = DUCT_PATH[0], DUCT_PATH[1]
        f = (x - x0) / (x1 - x0)
        return y0 + f * (y1 - y0), z0 + f * (z1 - z0)
    return lerp(DUCT_PATH, x)

LIP_NOSE = 10.0           # longueur du bec de levre, en avant du plan de levre
LIP_RISE = 3.0            # rayon de levre : la cloche interne s'ouvre de 3 mm

def caret_t(x):
    """0 = section caret (bouche), 1 = section ronde."""
    return min(max((x - 620.0) / (X_ROUND - 620.0), 0.0), 1.0)

def duct_sect(x, g, wall=0.0, npts=40):
    """Section du conduit : parallelogramme arrondi a la bouche, cercle a x 830."""
    t = caret_t(x)
    ya, za = duct_axis(x)
    a = CARET_A + (DUCT_R - CARET_A) * t + wall
    b = CARET_B + (DUCT_R - CARET_B) * t + wall
    n = CARET_N + (2.0 - CARET_N) * t
    cant = math.radians(CARET_CANT * (1.0 - t))
    pts = []
    for k in range(npts):
        th = 2 * math.pi * k / npts
        c_, s_ = math.cos(th), math.sin(th)
        yy = a * math.copysign(abs(c_) ** (2.0 / n), c_)
        zz = b * math.copysign(abs(s_) ** (2.0 / n), s_)
        yy += zz * math.tan(cant)
        pts.append((g * (ya + yy), za + zz))
    return cq.Workplane("YZ").workplane(offset=x).polyline(pts).close().wire().val()

def duct_bore_r(x):
    t = caret_t(x)
    return CARET_A + (DUCT_R - CARET_A) * t

def circ_wire(x, yc, zc, r, n=48):
    pts = [(yc + r * math.cos(2 * math.pi * k / n), zc + r * math.sin(2 * math.pi * k / n))
           for k in range(n)]
    return cq.Workplane("YZ").workplane(offset=x).polyline(pts).close().wire().val()

def loft_wires(ws, ruled=True):
    return cq.Solid.makeLoft(ws, ruled)

def sect_wire(x, inset=0.0, n=56):
    w, zb, zt, zc = fuse_at(x)
    wi, zti, zbi = max(w - inset, 0.4), zt - inset, zb + inset
    pts = []
    m = n // 2
    for k in range(m + 1):
        s = k / m
        pts.append((wi * s, zti + (zc - zti) * s ** N_SECT))
    for k in range(1, m + 1):
        s = 1.0 - k / m
        pts.append((wi * s, zbi + (zc - zbi) * s ** N_SECT))
    pts = pts + [(-y, z) for y, z in reversed(pts[1:-1])]
    return cq.Workplane("YZ").workplane(offset=x).polyline(pts).close().wire().val()

# ─── revision J : aile remontee ───
# Le root passe de z -57 a -20 (+37 mm) et l'anhedral geometrique de 4 a 5 deg.
# Motif : en revision H l'extrados d'emplanture etait 26 mm SOUS le haut de la bouche,
# donc l'entree ressortait au-dessus de l'aile et il restait un canal entre le dessous
# de l'aile et le capot. Avec +37 mm l'aile coiffe l'entree.
# L'anhedral passe a 6 deg pour compenser le dieder effectif qu'ajoute une aile
# d'epaule (+1,5 deg equivalent estime) : le treillis donne Cl_beta -0,0144 contre
# -0,0114 en rev H, et zeta 0,108 contre 0,115 — critere 0,08.
import geomE as _g
_g.Z_ROOT = -20.0
_g.ANH    = 6.0
print('aile : root z %.0f, anhedral %.1f deg (rev H : -57 et 4,0)'
      % (_g.Z_ROOT, _g.ANH), flush=True)

print('── cellule ──', flush=True)
# ─── fuselage ───
XS = sorted(set([f[0] for f in FUSE] + [20.0 * i for i in range(1, 100)] + [1.5, LEN]))
XS = [x for x in XS if 1.5 <= x <= LEN]
env = loft_wires([sect_wire(x) for x in XS])
body = cq.Workplane(obj=env)
print('fuselage %.0f cm3' % (env.Volume() / 1000), flush=True)

# ─── verriere ───
cw = []
for x, w, zb, zt in CANOPY:
    if w < 2.0:
        cw.append(cq.Vertex.makeVertex(x, 0, 0.5 * (zb + zt)))
        pts = [(1.0, zb), (0.0, 0.5 * (zb + zt)), (-1.0, zb)]
        cw[-1] = cq.Workplane("YZ").workplane(offset=x).polyline(pts).close().wire().val()
        continue
    pts = []
    N = 32
    for k in range(N + 1):
        a = math.pi * k / N
        pts.append((w * math.cos(a), zb + (zt - zb) * math.sin(a) ** 0.85))
    cw.append(cq.Workplane("YZ").workplane(offset=x).polyline(pts).close().wire().val())
body = body.union(cq.Workplane(obj=loft_wires(cw)), clean=False)
print('+ verriere', flush=True)

# ─── aile + becquet ───
def naca(t, s):
    return 5 * t * (0.2969 * math.sqrt(s) - 0.1260 * s - 0.3516 * s * s
                    + 0.2843 * s ** 3 - 0.1036 * s ** 4)

def airfoil_xz(x_le, z, c, t, n=36):
    up, lo = [], []
    for k in range(n + 1):
        s = 0.5 - 0.5 * math.cos(math.pi * k / n)
        th = naca(t, s) * c
        up.append((x_le + s * c, z + th)); lo.append((x_le + s * c, z - th))
    return up + lo[::-1][1:-1]

# ─── elevons braques (variante E) ───
# Meme modelisation qu'en revision D (variante V1P_E6) : le profil se courbe AUTOUR
# de la charniere a 78 % de corde, par rotation progressive (smoothstep) sur 2 x 6 %
# de corde. Surface continue, pas de fente. Emprise y 130 a 686, nervure de 10 mm
# (y 300-310) comprise, avec un decrochement de 4 mm de long aux deux extremites.
ELEV_DEFL = float(os.environ.get('ELEV_DEFL', '-8.0'))   # deg, + = bord de fuite BAS
ELEV_Y0, ELEV_Y1 = 130.0, 686.0
HINGE, BLEND = 0.78, 0.06

def smoothstep(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3.0 - 2.0 * u)

def airfoil_xz_elev(x_le, z, c, t, defl_deg, n=36):
    """Profil avec la partie arriere flechie autour de la charniere."""
    if abs(defl_deg) < 1e-9:
        return airfoil_xz(x_le, z, c, t, n)
    xh, zh = x_le + HINGE * c, z
    d = math.radians(defl_deg)
    def bend(x, zz):
        s_ = (x - x_le) / c
        th = d * smoothstep((s_ - (HINGE - BLEND)) / (2 * BLEND))
        if th == 0.0: return (x, zz)
        dx, dz = x - xh, zz - zh
        ct, st = math.cos(th), math.sin(th)
        return (xh + dx * ct + dz * st, zh - dx * st + dz * ct)
    up, lo = [], []
    for k in range(n + 1):
        s_ = 0.5 - 0.5 * math.cos(math.pi * k / n)
        th_ = naca(t, s_) * c
        up.append(bend(x_le + s_ * c, z + th_))
        lo.append(bend(x_le + s_ * c, z - th_))
    return up + lo[::-1][1:-1]

# stations : 128/132 et 682/686 encadrent les decrochements d'extremite
WSEC_Y = [(0.0, 0.0), (ELEV_Y0 - 2, 0.0), (ELEV_Y0 + 2, 1.0), (LERX_Y, 1.0),
          (300.0, 1.0), (500.0, 1.0), (ELEV_Y1 - 4, 1.0), (ELEV_Y1, 0.0), (Y_TIP, 0.0)]
wsec = []
for y, fe in WSEC_Y:
    xl = LERX_APEX + (le_x(LERX_Y) - LERX_APEX) * (y / LERX_Y) if y < LERX_Y else le_x(y)
    t = 0.09 if y >= LERX_Y else 0.09 * (0.55 + 0.45 * y / LERX_Y)
    pts = airfoil_xz_elev(xl, wz(y), TE_X - xl, t, ELEV_DEFL * fe)
    wsec.append(cq.Workplane("XZ").workplane(offset=-y).polyline(pts).close().wire().val())
wing = loft_wires(wsec)
_c130 = TE_X - (LERX_APEX + (le_x(LERX_Y) - LERX_APEX) * (ELEV_Y0 / LERX_Y))
_c686 = TE_X - le_x(ELEV_Y1)
print('   elevons %+.1f deg, y %.0f a %.0f ; bord de fuite deplace de %+.1f mm a y %.0f '
      'et %+.1f mm a y %.0f'
      % (ELEV_DEFL, ELEV_Y0, ELEV_Y1,
         -(1 - HINGE) * _c130 * math.tan(math.radians(ELEV_DEFL)), ELEV_Y0,
         -(1 - HINGE) * _c686 * math.tan(math.radians(ELEV_DEFL)), ELEV_Y1), flush=True)
body = body.union(cq.Workplane(obj=wing), clean=False).union(
    cq.Workplane(obj=wing.mirror("XZ")), clean=False)
print('+ aile', flush=True)

# ─── derives ───
cc, ss = math.cos(math.radians(FIN_CANT)), math.sin(math.radians(FIN_CANT))
dxf = FIN_H * math.tan(math.radians(FIN_SWEEP))
y0f, z0f = fin_root(FIN_X_ROOT + 0.4 * FIN_C_ROOT)
def fin_wire(s):
    cr = FIN_C_ROOT + (FIN_C_TIP - FIN_C_ROOT) * s
    xr = FIN_X_ROOT + dxf * s
    yy = y0f + FIN_H * s * ss
    zz = z0f + FIN_H * s * cc - 26.0 * (1 - s)
    pts = [(px, yy + (py - 0.0)) for px, py in airfoil_xz(xr, 0.0, cr, 0.08, n=20)]
    return cq.Workplane("XY").workplane(offset=zz).polyline(pts).close().wire().val()
fin = loft_wires([fin_wire(0.0), fin_wire(1.0)])
body = body.union(cq.Workplane(obj=fin), clean=False).union(
    cq.Workplane(obj=fin.mirror("XZ")), clean=False)
# derives ventrales
# Revision J : les derives ventrales sont re-emplanturees. Leur pied etait une
# corde a z constant posee a y 70 ; or la peau remonte fortement vers l'arriere
# (z -46 a x 1720 mais -5 a x 1900 a cette distance de l'axe), si bien que le pied
# ne touchait plus le fuselage au-dela de x 1813 et ne tenait que par l'aile, qui
# passait juste en dessous. L'aile remontee de 37 mm a supprime ce pont et les deux
# derives se sont retrouvees FLOTTANTES (3 composantes connexes au controle).
# Elles sont ramenees a y 40, ou la peau reste sous z -47 sur toute la corde, et le
# pied est pose a z -42, donc DANS le fuselage d'un bout a l'autre.
VF_J = dict(x0=1720.0, c=240.0, h=95.0, y=40.0, cant=35.0, z0=-42.0)
vf = VF_J; cv = math.radians(vf['cant'])
def vfin_wire(s):
    c = vf['c'] * (1 - 0.55 * s)
    xr = vf['x0'] + 90.0 * s
    yy = vf['y'] + vf['h'] * s * math.sin(cv)
    zz = vf['z0'] - vf['h'] * s * math.cos(cv)
    pts = [(px, yy + py) for px, py in airfoil_xz(xr, 0.0, c, 0.07, n=16)]
    return cq.Workplane("XY").workplane(offset=zz).polyline(pts).close().wire().val()
vfin = loft_wires([vfin_wire(0.0), vfin_wire(1.0)])
body = body.union(cq.Workplane(obj=vfin), clean=False).union(
    cq.Workplane(obj=vfin.mirror("XZ")), clean=False)
print('+ derives', flush=True)

# ─── carenages d'entree (joues) ───
def cheek_wire_unused(x, g):
    ya, za = duct_axis(x)
    flank = fuse_at(x)[0]
    R = CHEEK_R0 + (CHEEK_R1 - CHEEK_R0) * min(max((x - X_LIP) / 200.0, 0.0), 1.0)
    if x < X_LIP:         # bec : l'exterieur se rabat sur l'alesage evase (paroi 1 mm)
        u = min((X_LIP - x) / LIP_NOSE, 1.0)
        R = R - (R - (BELL_R + LIP_RISE + 1.0)) * math.sin(0.5 * math.pi * u)
    if x <= X_BLEND0:
        y_out = ya + R
    else:
        f = min((x - X_BLEND0) / (X_BLEND1 - X_BLEND0), 1.0)
        y_out = max(ya + R * (1 - f), flank + R * (1 - f) * 0.6)
    y_in = min(ya - R, flank - 10.0)
    b = R * (1.0 + 0.25 * min(max((x - X_BLEND0) / 200.0, 0.0), 1.0))
    yc, a = 0.5 * (y_in + y_out), 0.5 * (y_out - y_in)
    pts = []
    n = 48
    for k in range(n):
        t = 2 * math.pi * k / n
        c_, s_ = math.cos(t), math.sin(t)
        pts.append((g * (yc + a * math.copysign(abs(c_) ** (2 / 2.4), c_)),
                    za + b * math.copysign(abs(s_) ** (2 / 2.4), s_)))
    return cq.Workplane("YZ").workplane(offset=x).polyline(pts).close().wire().val()

XC = [600.0, 622.0, 644.0, 668.0, 696.0, 730.0, 768.0, 810.0, 855.0, 905.0,
      960.0, 1020.0, 1085.0, 1145.0]
def lip_cutter(g, y_lip=None):
    """Demi-espace en amont du plan de levre caret : fleche 50 deg en plan
    (bord exterieur en avant) et 18 deg en profil (bord bas en avant)."""
    nx, ny, nz = 1.0, -g * math.tan(math.radians(LAM_P)), -math.tan(math.radians(LAM_V))
    L = math.sqrt(nx * nx + ny * ny + nz * nz)
    n = cq.Vector(nx / L, ny / L, nz / L)
    ya, za = duct_axis(X_LIP_C)
    p0 = cq.Vector(X_LIP_C, g * ya, za)
    pl = cq.Plane(origin=p0, xDir=cq.Vector(0, 0, 1), normal=n)
    return cq.Workplane(pl).rect(1400, 1400).extrude(-900)
for g in (1, -1):
    ch = cq.Workplane(obj=loft_wires([duct_sect(x, g, wall=3.5) for x in XC]))
    body = body.union(ch.cut(lip_cutter(g), clean=False), clean=False)
print('+ entrees caret avec diverter', flush=True)

# ─── pieces internes a la baie : pattes de tube (+ anneau en variante scellee) ───
# elles doivent etre ajoutees au corps ET retranchees de la cavite de baie,
# sinon le negatif les efface.
BAY_SOLIDS = None
def _add_bay(sh):
    global BAY_SOLIDS
    BAY_SOLIDS = sh if BAY_SOLIDS is None else BAY_SOLIDS.union(sh, clean=False)

def inside_sec(x, y, z):
    w, zb, zt, zc = fuse_at(x)
    if abs(y) > w: return False
    s_ = abs(y) / w
    return (zb + (zc - zb) * s_ ** N_SECT) <= z <= (zt + (zc - zt) * s_ ** N_SECT)

def surf_r(x, ang):
    """Rayon de la peau dans la direction `ang` : les pattes s'arretaient a la
    demi-largeur, ce qui les faisait ressortir au-dessus et au-dessous."""
    c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    lo, hi = 10.0, 260.0
    for _ in range(40):
        m = 0.5 * (lo + hi)
        if inside_sec(x, m * c, m * s_): lo = m
        else: hi = m
    return lo

for ang in (90.0, 210.0, 330.0):
    r_out = min(surf_r(1650.0, ang), surf_r(1664.0, ang)) - 1.5
    r_in = 24.0 if VAR == 'directe' else 50.0
    br = (cq.Workplane("XY").workplane(offset=-6.0)
          .moveTo(1650.0, r_in).lineTo(1664.0, r_in)
          .lineTo(1664.0, r_out).lineTo(1650.0, r_out).close()
          .extrude(12.0)
          .rotate((1650.0, 0, 0), (1670.0, 0, 0), ang))
    _add_bay(br)
    print('   patte %3.0f deg : r %.1f -> %.1f mm' % (ang, r_in, r_out), flush=True)
print('+ 3 pattes de suspension de tube', flush=True)

if VAR == 'scelle':
    ring = (cq.Workplane("YZ").workplane(offset=X_JET + 2).circle(R_SHIELD + 4)
            .extrude(X_TUBE0 - X_JET - 1))
    _add_bay(ring)
    print('+ anneau d\'etancheite (annulaire secondaire ferme)', flush=True)
else:
    print('  annulaire secondaire ouvert', flush=True)

body = body.union(BAY_SOLIDS, clean=False)


# ─── 3ter. ecopes d'ouie LEGERES (revision J) ───
# La rev G avait des hottes de 26 mm : +151 Pa mais x13 d'air avale au culot et x3 de
# peau chaude — defavorable SOUS EJECTEUR, ou le debit de baie est impose par
# l'entrainement. Avec la tuyere directe il n'y a plus d'entrainement : le debit n'est
# plus mu que par l'ecart de pression ouies-culot, et la recuperation d'entree redevient
# le levier. Hauteur ramenee a 14 mm (couche limite 25 mm a x 1475) : l'ecope prend le
# haut de la couche limite sans la saillie qui avait coute cher en rev G.
SC_H, SC_DEG, SC_T = 14.0, 9.0, 2.0
SC_L = SC_H / math.tan(math.radians(SC_DEG))

def surf_z(x, y, side, off):
    w, zb, zt, zc = fuse_at(x)
    s_ = min(abs(y) / w, 1.0)
    z = (zt + (zc - zt) * s_ ** N_SECT) if side == 'top' else (zb + (zc - zb) * s_ ** N_SECT)
    return z + (off if side == 'top' else -off)

def hood_wire(x, ya_, yb_, side, off, drop=34.0):
    ys_ = [ya_ + (yb_ - ya_) * k / 12 for k in range(13)]
    top = [(y, surf_z(x, y, side, off)) for y in ys_]
    bot = [(y, surf_z(x, y, side, -drop)) for y in reversed(ys_)]
    return cq.Workplane("YZ").workplane(offset=x).polyline(top + bot).close().wire().val()

def hood(x0, x1, ya_, yb_, side, h0, t=0.0, nst=9):
    ws = []
    for k in range(nst + 1):
        x = x0 + (x1 - x0) * k / nst
        h = h0 * (1.0 - (x - x0) / (x1 - x0)) - 0.5 * ((x - x0) / (x1 - x0))
        ws.append(hood_wire(x, ya_ + t, yb_ - t, side, h - t))
    return loft_wires(ws)

SCOOPS = []
for _nm, _sd, _x0, _x1, _ya, _yb, _fr in VENTS:
    _xm, _xe = _x0 - 14.0, _x0 - 14.0 + SC_L
    _out = cq.Workplane(obj=hood(_xm, _xe, _ya - 3, _yb + 3, _sd, SC_H))
    _in  = cq.Workplane(obj=hood(_xm - 7.0, _xe, _ya - 3, _yb + 3, _sd, SC_H, t=SC_T))
    SCOOPS.append(_out.cut(_in, clean=False).cut(cq.Workplane(obj=env), clean=False))
for _sc in SCOOPS:
    body = body.union(_sc, clean=False)
print('+ %d ecopes legeres (h %.0f mm, dos a %.0f deg)' % (len(SCOOPS), SC_H, SC_DEG), flush=True)

print('── negatif ──', flush=True)
# ─── 1. alesage d'admission : de l'avant de la levre a engine_face ───
XD = [590.0, 612.0, 634.0, 656.0, 680.0, 712.0, 748.0, 788.0, 828.0, 872.0,
      918.0, 966.0, 1014.0, 1062.0, 1110.0, 1150.0, 1185.0, X_BRANCH1]
NEG = []
for g in (1, -1):
    NEG.append(cq.Workplane(obj=loft_wires([duct_sect(x, g) for x in XD])))
# ─── 2. fusion progressive : ovale (2 branches jointives) -> rond, a AIRE CONSTANTE ───
# La fusion en Y brutale de la revision G perdait 0,31 q sur 90 mm, deux fois plus que
# tout le conduit amont. Ici les branches arrivent paralleles (7 deg) et la section
# passe d'une ellipse 116 x 58 a un cercle Ø82 sans variation d'aire.
A_TRUNK = math.pi * R_FACE ** 2
def merge_wire(x, n=56):
    t = min(max((x - X_BRANCH1) / (X_MERGE1 - X_BRANCH1), 0.0), 1.0)
    a = 2 * DUCT_R + (R_FACE - 2 * DUCT_R) * t
    b = A_TRUNK / (math.pi * a)
    zc = -2.0 + 2.0 * t
    pts = [(a * math.cos(2 * math.pi * k / n), zc + b * math.sin(2 * math.pi * k / n))
           for k in range(n)]
    return cq.Workplane("YZ").workplane(offset=x).polyline(pts).close().wire().val()
XM = [X_BRANCH1 + (X_MERGE1 - X_BRANCH1) * k / 14 for k in range(15)]
NEG.append(cq.Workplane(obj=loft_wires([merge_wire(x) for x in XM])))
NEG.append(cq.Workplane("YZ").workplane(offset=X_MERGE1 - 6).circle(R_FACE)
           .extrude(X_FACE - X_MERGE1 + 6))
print('   fusion %.0f -> %.0f mm, aire %.0f -> %.0f mm2'
      % (X_BRANCH1, X_MERGE1, math.pi * 2 * DUCT_R * (A_TRUNK / (math.pi * 2 * DUCT_R)), A_TRUNK),
      flush=True)
print('+ admission', flush=True)

# ─── 3. baie moteur ───
XB = [X_FW] + [X_FW + (LEN - X_FW) * k / 32 for k in range(1, 33)]
bay = cq.Workplane(obj=loft_wires([sect_wire(x, SKIN) for x in XB]))
eng = cq.Workplane("YZ").workplane(offset=X_FW).circle(R_SHIELD).extrude(X_JET + 6 - X_FW)
tub = cq.Workplane(obj=loft_wires([circ_wire(x, 0, 0, r) for x, r in TUBE_OUT]))
bay = bay.cut(eng, clean=False).cut(tub, clean=False).cut(BAY_SOLIDS, clean=False)
NEG.append(bay)
print('+ baie %.0f cm3' % (bay.val().Volume() / 1000), flush=True)

# ─── 3bis. ecopes d'ouie : RETIREES en revision H ───
# Mesure rev G : +151 Pa seulement sur le plenum avant (3 N), mais l'air aspire par
# l'annulaire de culot est multiplie par 13 (0,026 contre 0,002 kg/s) et la surface de
# peau au-dessus de 60 deg C triple (23 contre 8,5 cm2). Bilan net defavorable tant que
# l'ejecteur fixe la depression de baie. A retester avec la tuyere directe.
print('  ecopes d\'ouie retirees (bilan rev G defavorable)', flush=True)

# ─── 4. ouies ───
# Revision J : le decoupeur de fente SUIT LA PEAU. Jusqu'ici c'etait un pave a z
# constant, borne par la hauteur de l'echine (y = 0) ; or la peau descend vite quand
# on s'eloigne de l'axe (a x 1440, z 82 a y 36 mais z 59 a y 70). Le pave ne
# traversait donc la peau que pres du bord interieur de la fente : les ouies dorsales
# n'etaient ouvertes qu'a moitie environ, depuis la revision E. Les aires de fente
# declarees dans la fiche de conditions limites etaient d'autant surestimees — ce qui
# recoupe ton observation que les surfaces vent_* surestiment le debit.
def slot_cutter(side, x0, x1, yc, hw, nst=7, ny=12):
    ws = []
    for i in range(nst + 1):
        x = x0 + (x1 - x0) * i / nst
        ys = [yc - hw + 2 * hw * k / ny for k in range(ny + 1)]
        top = [(y, surf_z(x, y, side, 12.0)) for y in ys]
        bot = [(y, surf_z(x, y, side, -(2 * SKIN + 6.0))) for y in reversed(ys)]
        ws.append(cq.Workplane("YZ").workplane(offset=x)
                  .polyline(top + bot).close().wire().val())
    return loft_wires(ws)

for name, side, x0, x1, ya, yb in [(v[0], v[1], v[2], v[3], v[4], v[5]) for v in VENTS]:
    free = [v[6] for v in VENTS if v[0] == name][0]
    yc = 0.5 * (ya + yb); hw = 0.5 * (yb - ya) * free     # largeur equivalente (grille)
    NEG.append(cq.Workplane(obj=slot_cutter(side, x0, x1, yc, hw)))
    print('   fente %-12s y %6.1f .. %6.1f  (suit la peau)' % (name, yc - hw, yc + hw), flush=True)
print('+ ouies', flush=True)

# ─── 5. veine chaude : disque jet_inlet -> tube -> culot ───
hot = cq.Workplane("YZ").workplane(offset=X_JET).circle(R_JET).extrude(14.0 if VAR == 'directe' else 26.0)
_xc0 = X_JET + 10 if VAR == 'directe' else X_JET + 20
_xc1 = X_TUBE_START + (28.0 if VAR == 'directe' else 4.0)
if abs(TUBE_IN[0][1] - R_JET) < 1e-6:
    cone = cq.Solid.makeCylinder(R_JET, max(_xc1 - _xc0, 2.0),
                                 V(_xc0, 0, 0), V(1, 0, 0))
else:
    cone = cq.Solid.makeCone(R_JET, TUBE_IN[0][1], max(_xc1 - _xc0, 2.0),
                             V(_xc0, 0, 0), V(1, 0, 0))
hot = hot.union(cq.Workplane(obj=cone), clean=False)
# L'alesage est lofte d'un seul tenant jusqu'au-dela du culot : le cylindre de
# sortie ajoute en bout (rev F a H) creait une couronne degeneree de 0,01 mm a
# x 1998 quand son rayon ne retombait pas exactement sur celui du loft, et la
# peau de l'alesage se detachait alors du corps (2 composantes connexes).
_TIB = list(TUBE_IN) + [(LEN + 6.0, TUBE_IN[-1][1])]
hot = hot.union(cq.Workplane(obj=loft_wires(
    [circ_wire(x, 0, 0, r) for x, r in _TIB])), clean=False)
NEG.append(hot)
print('+ veine chaude', flush=True)

# ─── percage sequentiel (moins gourmand qu'un negatif fusionne) ───
if os.environ.get('VISU'):
    nv = 2 if os.environ.get('VISU') == '2' else 0
    for i, nsolid in enumerate(NEG[:nv]):
        body = body.cut(nsolid, clean=False)
        print('   percage visu %d/%d' % (i + 1, nv), flush=True)
    print('   MODE VISU : %d percages sur %d' % (nv, len(NEG)), flush=True)
else:
    for i, nsolid in enumerate(NEG):
        body = body.cut(nsolid, clean=False)
        print('   percage %d/%d' % (i + 1, len(NEG)), flush=True)
sol = body.val()
print('\ncorps : volume %.0f cm3   surface %.0f cm2   valide %s'
      % (sol.Volume() / 1000, sol.Area() / 100, sol.isValid()), flush=True)

# maillage fin, puis reecriture en ASCII compact (le format des exports rev D,
# mais a 4 decimales : ~110 octets par triangle au lieu de 250)
tmp = os.path.join(OUT, '_tmpJE_%s.stl' % VAR)
sol.exportStl(tmp, tolerance=0.018, angularTolerance=0.055, ascii=False)
import struct
with open(tmp, 'rb') as f:
    f.read(80); n = struct.unpack('<I', f.read(4))[0]; raw = f.read(n*50)
dst = os.path.join(OUT, ('jet_revJ_VISU_%s.stl' if os.environ.get('VISU') else 'jet_revJE_CFD_regions_%s.stl') % VAR)
with open(dst, 'w') as g:
    g.write('solid corps\n')
    for i in range(n):
        v = struct.unpack('<12f', raw[i*50:i*50+48])
        g.write(' facet normal %.4f %.4f %.4f\n  outer loop\n' % v[0:3])
        g.write('   vertex %.4f %.4f %.4f\n' % v[3:6])
        g.write('   vertex %.4f %.4f %.4f\n' % v[6:9])
        g.write('   vertex %.4f %.4f %.4f\n' % v[9:12])
        g.write('  endloop\n endfacet\n')
    g.write('endsolid corps\n')
os.remove(tmp)
print('%d triangles, %.1f Mo' % (n, os.path.getsize(dst)/1e6))
if not os.environ.get('VISU'):
    cq.exporters.export(body, os.path.join(OUT, 'jet_revJE_CFD_regions_%s.step' % VAR))
print('exporte regions_%s (.stl ascii + .step)' % VAR, flush=True)
with open(os.path.join(OUT, 'corpsJE_%s.json' % VAR), 'w') as f:
    json.dump(dict(volume_cm3=sol.Volume() / 1000, aire_cm2=sol.Area() / 100,
                   valide=sol.isValid()), f)
