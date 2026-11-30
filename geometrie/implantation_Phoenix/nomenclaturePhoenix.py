#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Phoenix — nomenclature de l'implantation interne.

Ecarts avec la revision E :
  - turbine KingTech K-142G4 (O92 x 235, 1300 g) au lieu de la P100-RX ;
  - fut d'admission O82 au lieu de O72, et branches sur le trace Phoenix ;
  - TUYERE DIRECTE O59 exterieur au lieu du tube de melange O112 : la baie
    arriere se vide, et le tube s'allege de 220 a 150 g ;
  - aile remontee de 37 mm : tout ce qui est loge dans l'aile monte d'autant ;
  - cellules de carburant de bord d'attaque d'aile ;
  - pattes de suspension de tube et ecopes d'ouie ajoutees.
"""
from conduitsPhoenix import BRANCH, TRUNK, TUBE_PROF, X_FACE, R_FACE

DZW = 37.0        # remontee de l'aile (root z -57 -> -20)

I = []
def box(name, grp, m, x0, x1, yc, dy, zc, dz, chk='strict', cross=()):
    I.append(dict(n=name, g=grp, m=m, k='box', p=(x0, x1, yc, dy, zc, dz),
                  chk=chk, cross=set(cross)))
def cyl(name, grp, m, x0, x1, yc, zc, r, chk='strict', cross=()):
    I.append(dict(n=name, g=grp, m=m, k='cyl', p=(x0, x1, yc, zc, r),
                  chk=chk, cross=set(cross)))

PF, EC, TB, TU = 'pare-feu', 'ecran ceramique', 'tuyere directe', 'turbine K-142G4'
CT, F5 = 'fut O82 + fusion', 'cadre-anneau F5'
DD, DG, SE = 'conduit caret droit', 'conduit caret gauche', 'reservoir-selle'
CA = 'cellules de BA d\'aile'
PT = 'pattes de tube x3'

# ─── propulsion ───
cyl(TU, 'prop', 1300, 1375, 1610,  0,  0, 46.0, cross=(PF, EC, CT, F5))
cyl(EC, 'prop',  150, 1370, 1620,  0,  0, 52.0,
    cross=(PF, CT, F5, 'ligne alim. moteur', SE, TU))
I.append(dict(n=TB, g='prop', m=150, k='prof', p=(TUBE_PROF,), chk='strict',
              cross={F5, PT, EC, TU}))
box(PT, 'prop', 45, 1650, 1664, 0, 176, 0, 176, chk='fit',
    cross=(TB, F5, 'poutre de derive D', 'poutre de derive G'))
box('pompe + vannes',   'prop',  110, 1185, 1250,  0, 56, -68, 36)
box('filtre carburant', 'prop',   70, 1290, 1350,  0, 40, -70, 32)
box('boitier ECU',      'prop',   90,  430,  500,  0, 56,  -6, 40)

# ─── conduits d'alimentation d'air ───
I.append(dict(n=DD, g='air', m=85, k='duct', p=(BRANCH, +1), chk='fit',
              cross={'cadre F2', 'cadre F3', 'longeron avant', DG, CT, CA}))
I.append(dict(n=DG, g='air', m=85, k='duct', p=(BRANCH, -1), chk='fit',
              cross={'cadre F2', 'cadre F3', 'longeron avant', DD, CT, CA}))
I.append(dict(n=CT, g='air', m=75, k='duct', p=(TRUNK, +1), chk='fit',
              cross={PF, 'ame laterale D', DD, DG, TU, EC, SE, 'longeron avant'}))

# ─── carburant ───
I.append(dict(n=SE, g='fuel', m=240, k='tank', p=(1148.0, 1362.0, -40.0),
              chk='fit', cross={CT, EC, 'ligne alim. moteur', 'ligne UAT - selle',
                                'ame laterale D', 'longeron avant', DD, DG}))
I.append(dict(n=CA, g='fuel', m=170, k='wingtank', p=(118.0, 340.0),
              chk='wing', cross={'longeron avant', 'train principal D',
                                 'train principal G', DD, DG, 'ame laterale D'}))
box('UAT dorsal',        'fuel',   60, 1265, 1360,  0, 70,  68, 34,
    cross=('ligne UAT - selle', SE, CT))
cyl('ligne alim. moteur','fuel',   25, 1320, 1420, 48, -30,  5.0, chk='fit',
    cross=(PF, SE, EC, 'filtre carburant'))
cyl('ligne retour / purge','fuel', 15, 1180, 1300, -48, -70, 4.0,
    cross=('longeron avant', 'pompe + vannes', SE))
cyl('ligne UAT - selle', 'fuel',   12, 1280, 1340,  34,  44, 4.0, cross=(SE, 'UAT dorsal'))
cyl('raccords aile D',   'fuel',   30, 1145, 1165, 115, -18, 9.0, chk='fit',
    cross=(SE, 'longeron avant', CA, DD))
cyl('raccords aile G',   'fuel',   30, 1145, 1165,-115, -18, 9.0, chk='fit',
    cross=(SE, 'longeron avant', CA, DG))

# ─── avionique et energie ───
box('LiFe 2S 2200 x2',  'avio',  280,  260,  330,  0, 46, -20, 50)
box('LiPo 3S ECU',      'avio',  160,  340,  410,  0, 44, -22, 46)
box('SR2 + R10 REX',    'avio',   35,  520,  580,  0, 46,  22, 26)
box('Central Box 210',  'avio',   85,  600,  700,  0, 60,   4, 34)
box('ControlBox',       'avio',   40,  720,  790,  0, 50,   8, 28)
box('faisceau avant',   'avio',   90,  340, 1000, -52, 14,  26, 14, chk='fit',
    cross=('cadre F1', 'cadre F2', 'boitier ECU', 'ControlBox', 'Central Box 210'))
box('faisceau arriere', 'avio',   90, 1000, 1400, -74, 14, -40, 14, chk='fit',
    cross=('cadre F3', 'longeron avant', PF, DG, SE))

# ─── train (loge dans l'aile : remonte de 37 mm) ───
box('puits de train avant', 'gear', 280,  560,  680,  0, 60, -62, 62, chk='fit',
    cross=('faisceau avant',))
box('train principal D',    'gear', 330, 1288, 1378, 200, 56, -92+DZW, 70, chk='wing',
    cross=('longeron avant', F5, CA))
box('train principal G',    'gear', 330, 1288, 1378, -200, 56, -92+DZW, 70, chk='wing',
    cross=('longeron avant', F5, CA))

# ─── servos ───
box('servo elevon int. D', 'serv', 60, 1540, 1600, 170, 46, -34+DZW, 26, chk='wing', cross=(F5,))
box('servo elevon int. G', 'serv', 60, 1540, 1600, -170, 46, -34+DZW, 26, chk='wing', cross=(F5,))
box('servo elevon ext. D', 'serv', 60, 1620, 1680, 400, 46, -40+DZW, 24, chk='wing')
box('servo elevon ext. G', 'serv', 60, 1620, 1680, -400, 46, -40+DZW, 24, chk='wing')
box('servo de gouvernail D','serv',60, 1500, 1560,  84, 34,  34, 40, chk='fit',
    cross=('poutre de derive D', F5))
box('servo de gouvernail G','serv',60, 1500, 1560, -84, 34,  34, 40, chk='fit',
    cross=('poutre de derive G', F5))

# ─── structure ───
box('cadre F1',   'stru',  28,  330,  338,  0, 150, -30, 120, chk='fit',
    cross=('LiFe 2S 2200 x2', 'LiPo 3S ECU', 'faisceau avant'))
box('cadre F2',   'stru',  34,  700,  708,  0, 220, -10, 200, chk='fit',
    cross=('ControlBox', 'faisceau avant', DD, DG))
box('cadre F3',   'stru',  38, 1136, 1144,  0, 230,  -5, 210, chk='fit',
    cross=(SE, DD, DG, 'faisceau arriere', 'raccords aile D', 'raccords aile G'))
box(PF,           'stru',  95, 1364, 1372,  0, 230,  -5, 210, chk='fit',
    cross=(TU, EC, CT, SE, 'faisceau arriere', 'ligne alim. moteur', 'filtre carburant'))
box(F5,           'stru', 130, 1583, 1591,  0, 200, -20, 180, chk='fit',
    cross=(TU, EC, TB, 'poutre de derive D', 'poutre de derive G',
           'servo elevon int. D', 'servo elevon int. G',
           'servo de gouvernail D', 'servo de gouvernail G',
           'train principal D', 'train principal G', PT))
# longeron principal : DROIT EN PLAN, (y 110, x 1150) -> (y 700, x 1666), fleche 41,2 deg,
# 27,5 a 35 % de corde, soit 99-100 % de l'epaisseur locale sur toute l'envergure.
I.append(dict(n='longeron avant', g='stru', m=140, k='spar', p=('av', 26.0, 110.0, 700.0),
              chk='wing', cross={'train principal D', 'train principal G', CA,
                                 'ame laterale D'}))
# longeron arriere = ligne de charniere d'elevon, 78 % de corde
I.append(dict(n='longeron arriere', g='stru', m=90, k='spar', p=('ar', 20.0, 130.0, 686.0),
              chk='wing', cross={F5, 'servo elevon int. D', 'servo elevon int. G',
                                 'servo elevon ext. D', 'servo elevon ext. G',
                                 'poutre de derive D', 'poutre de derive G'}))
# caisson central : contourne le conduit (pas de cle traversante possible)
CC = ('CT', 'SE', 'longeron avant', 'cadre F3', CA, 'faisceau arriere',
      'ligne retour / purge', 'raccords aile D', 'raccords aile G',
      'pompe + vannes', 'filtre carburant', 'UAT dorsal', 'ligne UAT - selle', DD, DG)
_cc = (CT, SE, 'longeron avant', 'cadre F3', CA, 'faisceau arriere',
       'ligne retour / purge', 'raccords aile D', 'raccords aile G',
       'pompe + vannes', 'filtre carburant', 'UAT dorsal', 'ligne UAT - selle', DD, DG,
       'pont superieur', 'pont inferieur', 'ame laterale D', 'ame laterale G')
box('pont superieur',  'stru', 62, 1150, 1364,  0, 220,  50, 10, chk='fit', cross=_cc)
box('pont inferieur',  'stru', 62, 1150, 1364,  0, 220, -52, 10, chk='fit', cross=_cc)
box('ame laterale D',  'stru', 43, 1150, 1364,  102, 10,  -1, 102, chk='fit', cross=_cc)
box('ame laterale G',  'stru', 43, 1150, 1364, -102, 10,  -1, 102, chk='fit', cross=_cc)
box('poutre de derive D', 'stru', 70, 1480, 1800,  90, 14, 22, 134, chk='fit',
    cross=(F5, 'F6', 'servo de gouvernail D', 'longeron arriere'))
box('poutre de derive G', 'stru', 70, 1480, 1800, -90, 14, 22, 134, chk='fit',
    cross=(F5, 'F6', 'servo de gouvernail G', 'longeron arriere'))
# F6 : cadre-anneau arriere, base de 173 mm avec F5 pour reprendre le moment de pied
# de derive (61,5 N.m ultime) ; il reprend aussi le pied des derives ventrales
box('F6',         'stru',  55, 1756, 1764,  0, 190, 0, 180, chk='fit',
    cross=(TB, 'poutre de derive D', 'poutre de derive G'))
box('ecope dorsale D', 'stru', 6, 1386, 1474,  53, 56,  80, 26, chk='fit',
    cross=('poutre de derive D',))
box('ecope dorsale G', 'stru', 6, 1386, 1474, -53, 56,  80, 26, chk='fit',
    cross=('poutre de derive G',))
box('ecope ventrale',  'stru', 6, 1406, 1494,   0, 50, -98, 26, chk='fit')
