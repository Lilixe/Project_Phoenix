#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Revision E — geometrie externe (E2 : nez raccourci, verriere abaissee).

Referentiel : pointe de radome x = 0, longueur 2000 mm. Les stations internes
de la revision D sont decalees de DX = +50 (et non +120 comme en E1) :
l'avant-corps n'est allonge que de 50 mm, ce qui respecte la limite de 2 m du
cahier des charges.
z = 0 sur l'axe turbine, y = demi-envergure.

Forme :
  - avant-corps a aretes laterales (chines) type J-20, re-proportionne ;
  - entrees d'air DSI : bosse de compression + levre en fleche inverse,
    bouche ramenee a 23,8 cm2 par cote (E1 : 53 cm2, surdimensionnee) ;
  - verriere basse carenee dans l'echine jusqu'a x 1040 ;
  - double derive inclinee a 20°, 15 dm2 au total ;
  - poupe refermee sur le tube de poussee Ø72.
"""
import math

DX = 50.0            # decalage des stations de la revision D
LEN = 2000.0         # longueur hors tout

# ─────── fuselage : (x, demi-largeur, z_bas, z_haut, z_chine) ───────
# z_chine = hauteur du point le plus large (l'arete laterale).
FUSE = [
    (0.0,     0.0,  -20.0,  -20.0, -20.0),
    (51.0,   11.0,  -32.0,   -8.0, -22.0),
    (120.5,  26.0,  -47.0,    5.0, -24.0),
    (213.2,  44.0,  -62.0,   20.0, -24.0),
    (324.5,  62.0,  -76.0,   36.0, -22.0),
    (435.7,  77.0,  -87.0,   52.0, -18.0),
    (556.3,  90.0,  -95.0,   70.0, -12.0),
    (667.5, 100.0, -100.0,   86.0,  -6.0),
    (778.7, 107.0, -101.0,   97.0,   0.0),
    (890.0, 110.0, -101.0,  101.0,   4.0),
    (1040.0,110.0, -101.0,  101.0,   4.0),
    (1212.0,110.0, -100.0,   97.0,   2.0),      # = 1162 rev D
    (1336.0,110.0,  -99.0,   93.0,   0.0),
    (1483.0,106.0,  -95.0,   86.0,   0.0),      # = 1433 rev D
    # poupe : sections dimensionnees pour contenir le tube de poussee V2A
    # (rayon exterieur 56 jusqu'a x 1840, puis 36 a la sortie) + 2 mm de garde.
    # Regle : une section a arete d'exposant 2,6 contient un cercle de rayon R
    # si demi-largeur et demi-hauteur valent au moins 1,25 R.
    (1656.0, 97.0,  -88.0,   80.0,   0.0),      # = 1606 rev D
    (1779.0, 86.0,  -80.0,   74.0,   0.0),
    (1890.0, 72.0,  -72.0,   70.0,   0.0),
    (2000.0, 62.0,  -62.0,   60.0,   0.0),      # poupe refermee sur le tube V2B Ø92
]

# ─────── aile delta (inchangee, decalee de +50) ───────
SWEEP = 50.0
TAN_S = math.tan(math.radians(SWEEP))
Y_TIP, C_TIP = 700.0, 210.0
TE_X = 1763.0 + DX
C_ROOT_AX = C_TIP + Y_TIP*TAN_S
LE_AX = TE_X - C_ROOT_AX
ANH = 4.0
Z_ROOT = -57.0
HINGE = 0.78
ELEVONS = ((130.0, 300.0), (310.0, 686.0))

def le_x(y): return LE_AX + abs(y)*TAN_S
def chord(y): return TE_X - le_x(y)
def wz(y):   return Z_ROOT - abs(y)*math.tan(math.radians(ANH))

# ─────── becquet d'emplanture / chine (apex -> bord d'attaque a y_fin) ───────
# longueur de becquet conservee de E1 (289 mm en avant du BA d'emplanture)
LERX_APEX = LE_AX - 289.0
LERX_Y    = 180.0

# ─────── double derive ───────
FIN_S_TOT, FIN_CANT, FIN_H, FIN_TAPER = 15.0, 20.0, 360.0, 0.38
FIN_X_ROOT, FIN_Y_ROOT, FIN_SWEEP = 1480.0, 90.0, 45.0
FIN_C_ROOT = 2*(FIN_S_TOT/2*1e4)/(FIN_H*(1+FIN_TAPER))
FIN_C_TIP  = FIN_C_ROOT*FIN_TAPER
FIN_Z0     = 30.0
FIN_INSET  = 14.0          # retrait du pied par rapport a la ligne de plus grande largeur

# ─────── entrees d'air DSI ───────
DSI_LIP_X   = 690.0        # pointe avant de la levre (bord exterieur, fleche inverse)
DSI_LIP_SW  = -28.0        # fleche de la levre, negative = inversee
DSI_W       = 66.0         # largeur de bouche
DSI_H       = 46.0         # hauteur de bouche  -> 24,9 cm2 utiles apres conges
DSI_ZC      = -28.0        # centre de bouche
DSI_BUMP_X0 = 560.0        # debut de la bosse de compression
DSI_THROAT  = 850.0        # fin de la transition vers l'alesage Ø52 du conduit existant
DSI_FILL    = math.pi/4    # bouche elliptique -> 23,8 cm2 par cote
DSI_AREA    = DSI_W*DSI_H*DSI_FILL        # mm2 par cote

# ─────── verriere : basse, carenee dans l'echine ───────
# (x, demi-largeur, z_bas, z_haut) ; z_bas suit la ligne de dos, legerement encastre
CANOPY = [(420.0,  6.0, 42.7,  49.7), (460.0, 24.0, 48.6,  68.6),
          (510.0, 38.0, 56.1,  88.1), (560.0, 46.0, 63.5, 101.5),
          (610.0, 50.0, 70.7, 111.7), (660.0, 52.0, 77.9, 118.9),
          (710.0, 51.0, 83.2, 122.2), (760.0, 48.0, 88.1, 123.1),
          (810.0, 43.0, 91.1, 121.1), (860.0, 37.0, 92.9, 116.9),
          (910.0, 30.0, 94.0, 113.0), (970.0, 20.0, 94.0, 107.0),
          (1040.0, 8.0, 94.0, 101.0)]
CANOPY_GLASS_END = 860.0   # au-dela : carenage d'echine opaque

# ─────── derives ventrales (option) ───────
VENT_FIN = dict(x0=1720.0, c=240.0, h=95.0, y=70.0, cant=35.0)

def fuse_at(x):
    if x <= FUSE[0][0]: return FUSE[0][1:]
    if x >= FUSE[-1][0]: return FUSE[-1][1:]
    for i in range(len(FUSE)-1):
        if FUSE[i][0] <= x <= FUSE[i+1][0]:
            t = (x-FUSE[i][0])/(FUSE[i+1][0]-FUSE[i][0])
            return tuple(a+(b-a)*t for a, b in zip(FUSE[i][1:], FUSE[i+1][1:]))

def canopy_at(x):
    """(demi-largeur, z_bas, z_haut) de la verriere, None hors de son emprise."""
    if x < CANOPY[0][0] or x > CANOPY[-1][0]: return None
    for i in range(len(CANOPY)-1):
        if CANOPY[i][0] <= x <= CANOPY[i+1][0]:
            t = (x-CANOPY[i][0])/(CANOPY[i+1][0]-CANOPY[i][0])
            return tuple(a+(b-a)*t for a, b in zip(CANOPY[i][1:], CANOPY[i+1][1:]))

# Exposant de forme des faces : z = z_face + (z_chine - z_face)*(y/w)**N_SECT.
# N_SECT = 1 donnerait une section losange (c'etait le defaut de la version E1 :
# 222 cm2 a x 1000 au lieu de 321, et une quille en arete de couteau) ; 2,6 donne
# un pont et un ventre plats se refermant sur une arete laterale franche.
N_SECT = 2.6

def fin_root(x):
    """Point du pied de derive, pose sur le flanc superieur : (y, z).

    Le fuselage s'affine vers l'arriere (demi-largeur 106 a x 1483, 84 a x 1779) :
    un pied a y constant sortirait de la peau au-dela de x 1722. Le pied suit donc
    la surface, avec un retrait FIN_INSET sous l'arete laterale.
    """
    w, zb, zt, zc = fuse_at(x)
    if w <= FIN_INSET: return 0.0, zt
    y = w - FIN_INSET
    return y, zt + (zc-zt)*(y/w)**N_SECT

def section_poly(x, n=56):
    """Section a arete laterale : pont, arete (point le plus large), ventre."""
    w, zb, zt, zc = fuse_at(x)
    if w <= 0.2: return [(0.0, zb)]
    m = n//2
    pts = []
    for k in range(m+1):                      # pont : axe -> arete
        s = k/m
        pts.append((w*s, zt + (zc-zt)*s**N_SECT))
    for k in range(1, m+1):                   # ventre : arete -> axe
        s = 1.0 - k/m
        pts.append((w*s, zb + (zc-zb)*s**N_SECT))
    return pts

if __name__ == "__main__":
    print(f'longueur {LEN:.0f} mm   envergure {2*Y_TIP:.0f} mm   (rev D : 1950)')
    print(f'aile : corde axe {C_ROOT_AX:.1f}  BA axe {LE_AX:.1f}  BF {TE_X:.1f}')
    print(f'becquet : apex {LERX_APEX:.0f}  jonction y {LERX_Y:.0f}  '
          f'longueur {LE_AX-LERX_APEX:.0f} mm')
    print(f'derive : corde pied {FIN_C_ROOT:.0f}  saumon {FIN_C_TIP:.0f}  hauteur {FIN_H:.0f}  '
          f'inclinaison {FIN_CANT:.0f}°  allongement {FIN_H**2/(FIN_S_TOT/2*1e4):.2f}')
    print(f'bouche DSI : {DSI_W:.0f} x {DSI_H:.0f} -> {DSI_AREA/100:.1f} cm2/cote  '
          f'(branche Ø52 = {math.pi*26**2/100:.1f} cm2)')
    zt_max = max(c[3] for c in CANOPY)
    x_max = [c[0] for c in CANOPY if c[3] == zt_max][0]
    print(f'verriere : sommet z {zt_max:.0f} a x {x_max:.0f}  '
          f'({zt_max-fuse_at(x_max)[2]:.0f} mm au-dessus de l\'echine ; E1 : 60)')
    for x in (0, 324, 667, 890, 1336, 2000):
        w, zb, zt, zc = fuse_at(x)
        print(f'  x {x:4.0f} : demi-largeur {w:5.1f}  z {zb:6.1f} .. {zt:5.1f}  arete a z {zc:5.1f}')
