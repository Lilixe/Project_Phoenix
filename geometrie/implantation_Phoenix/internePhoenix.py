#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Phoenix — implantation interne : controle voxelique, centrage, inerties.
Referentiel geomE, aile remontee (root z -20, anhedral 6 deg)."""
import math, sys
import numpy as np
# --- chemins resolus par rapport au depot (voir GIT.md) ---
import os as _os
_ICI = _os.path.dirname(_os.path.abspath(__file__))
_GEO = _os.path.dirname(_ICI)   # dossier geometrie/
sys.path.insert(0, _GEO)
sys.path.insert(0, _os.path.join(_GEO, 'implantation_Phoenix'))
import geomE as g
g.Z_ROOT, g.ANH = -20.0, 6.0                       # aile Phoenix
g.VENT_FIN = dict(x0=1720.0, c=240.0, h=95.0, y=40.0, cant=35.0)
from geomE import (fuse_at, section_poly, fin_root, LE_AX, TE_X, C_ROOT_AX, C_TIP,
                   Y_TIP, TAN_S, le_x, chord, wz, LERX_APEX, LERX_Y, LEN, N_SECT,
                   canopy_at, FIN_X_ROOT, FIN_C_ROOT, FIN_C_TIP, FIN_H, FIN_CANT,
                   FIN_SWEEP)
from conduitsPhoenix import BRANCH, TRUNK, duct_at, duct_area, X_FACE, R_FACE
from nomenclaturePhoenix import I, PF, EC, TB, TU, CT, F5, DD, DG, SE, CA

SKIN_M, WING_M, FIN_M, FINISH_M = 1108.0, 1396.0, 250.0, 300.0
H = 4.0
NX = int(LEN/H)+2; NY = int(2*760/H)+2; NZ = int(2*300/H)+2
Y0, Z0 = -760.0, -300.0
def idx(ix, iy, iz): return (ix*NY + iy)*NZ + iz

from functools import lru_cache
@lru_cache(maxsize=16384)
def _fus(xr): return fuse_at(xr)
@lru_cache(maxsize=16384)
def _can(xr): return canopy_at(xr)

def inside(x, y, z, inset=10.0):
    xr = round(x, 1)
    if xr < 0 or xr > LEN: return False
    w, zb, zt, zc = _fus(xr)
    if w > inset:
        s = abs(y)/(w-inset)
        if s <= 1.0:
            if (zb+inset) + (zc-(zb+inset))*s**N_SECT <= z <= (zt-inset) + (zc-(zt-inset))*s**N_SECT:
                return True
    c = _can(xr)
    if c:
        cw, czb, czt = c
        hh = czt - czb
        if cw > inset and hh > inset and czb <= z <= czt-inset:
            t = (z-czb)/hh
            if abs(y) <= (cw-inset)*math.sqrt(max(0.0, 1.0-t*t)): return True
    return False

def vox_box(p):
    x0, x1, yc, dy, zc, dz = p
    ix = np.arange(int(x0/H), int(math.ceil(x1/H)))
    iy = np.arange(int((yc-dy/2-Y0)/H), int(math.ceil((yc+dy/2-Y0)/H)))
    iz = np.arange(int((zc-dz/2-Z0)/H), int(math.ceil((zc+dz/2-Z0)/H)))
    a, b, c = np.meshgrid(ix, iy, iz, indexing='ij')
    return idx(a, b, c).ravel()

def vox_cyl(p):
    x0, x1, yc, zc, r = p
    ix = np.arange(int(x0/H), int(math.ceil(x1/H)))
    iy = np.arange(int((yc-r-Y0)/H), int(math.ceil((yc+r-Y0)/H))+1)
    iz = np.arange(int((zc-r-Z0)/H), int(math.ceil((zc+r-Z0)/H))+1)
    a, b, c = np.meshgrid(ix, iy, iz, indexing='ij')
    yy = Y0 + b*H - yc; zz = Z0 + c*H - zc
    m = (yy*yy + zz*zz) <= r*r
    return idx(a[m], b[m], c[m]).ravel()

def vox_duct(p, wall=3.0):
    table, side = p
    out = []
    for ixx in range(int(table[0][0]/H), int(table[-1][0]/H)+1):
        s = duct_at(ixx*H, table)
        if not s: continue
        yc, zc, ay, az = s
        yc *= side
        R = max(ay, az)+wall
        iy = np.arange(int((yc-R-Y0)/H), int((yc+R-Y0)/H)+2)
        iz = np.arange(int((zc-R-Z0)/H), int((zc+R-Z0)/H)+2)
        b, c = np.meshgrid(iy, iz, indexing='ij')
        yy = (Y0 + b*H - yc); zz = (Z0 + c*H - zc)
        q = (yy/ay)**2 + (zz/az)**2
        qo = (yy/(ay+wall))**2 + (zz/(az+wall))**2
        m = (q >= 1.0) & (qo <= 1.0)
        out.append(idx(np.full(b[m].shape, ixx), b[m], c[m]).ravel())
    return np.concatenate(out) if out else np.array([], dtype=np.int64)

def vox_prof(p):
    prof = p[0]; out = []
    for ixx in range(int(prof[0][0]/H), int(prof[-1][0]/H)+1):
        x = ixx*H; r = prof[-1][1]
        for i in range(len(prof)-1):
            if prof[i][0] <= x <= prof[i+1][0]:
                t = (x-prof[i][0])/(prof[i+1][0]-prof[i][0])
                r = prof[i][1] + (prof[i+1][1]-prof[i][1])*t; break
        iy = np.arange(int((-r-Y0)/H), int((r-Y0)/H)+2)
        iz = np.arange(int((-r-Z0)/H), int((r-Z0)/H)+2)
        b, c = np.meshgrid(iy, iz, indexing='ij')
        yy = Y0+b*H; zz = Z0+c*H
        m = (yy*yy+zz*zz) <= r*r
        out.append(idx(np.full(b[m].shape, ixx), b[m], c[m]).ravel())
    return np.concatenate(out) if out else np.array([], dtype=np.int64)

def vox_tank(p):
    """Selle : interieur -10 mm, au-dessus de z_min, moins 9 mm de garde autour
    des conduits, de la cle d'aile et de l'UAT."""
    x0, x1, zmin = p
    keep = []
    for ixx in range(int(x0/H), int(x1/H)+1):
        x = ixx*H
        w, zb, zt, zc = fuse_at(x)
        for iy in range(int((-w-Y0)/H), int((w-Y0)/H)+1):
            y = Y0 + iy*H
            for iz in range(int((zmin-Z0)/H), int((zt-Z0)/H)+1):
                z = Z0 + iz*H
                if not inside(x, y, z, 10.0): continue
                bad = False
                for tb, sd in ((BRANCH, +1), (BRANCH, -1), (TRUNK, +1)):
                    s = duct_at(x, tb)
                    if s:
                        yc, zcc, ay, az = s
                        if ((y-sd*yc)/(ay+9))**2 + ((z-zcc)/(az+9))**2 <= 1.0:
                            bad = True; break
                if bad: continue
                if 1150 <= x <= 1364 and abs(y) <= 110 and (abs(z-50) <= 7 or abs(z+52) <= 7):
                    continue                                                  # ponts du caisson
                if 1150 <= x <= 1364 and abs(abs(y)-102) <= 7 and -55 <= z <= 57:
                    continue                                                  # ames du caisson
                if 1259 <= x <= 1366 and abs(y) <= 41 and 29 <= z <= 87: continue      # UAT
                keep.append(idx(ixx, iy, iz))
    return np.array(keep, dtype=np.int64)

def naca(t, s):
    return 5*t*(0.2969*math.sqrt(s)-0.1260*s-0.3516*s*s+0.2843*s**3-0.1036*s**4)

def x_spar_av(y):
    """Longeron principal : droit en plan, (110, 1150) -> (700, 1666)."""
    return 1150.0 + (1666.0-1150.0)*(abs(y)-110.0)/590.0

def wing_le(y):
    return LERX_APEX + (le_x(LERX_Y)-LERX_APEX)*(y/LERX_Y) if y < LERX_Y else le_x(y)
def wing_t(y):
    return 0.09 if y >= LERX_Y else 0.09*(0.55+0.45*y/LERX_Y)

def x_spar_ar(y):
    """Longeron arriere = ligne de charniere d'elevon, 78 % de corde."""
    return wing_le(abs(y)) + 0.78*(TE_X - wing_le(abs(y)))

def vox_spar(p):
    """Longeron en fleche : bande de largeur `wid` suivant la ligne, sur toute
    la hauteur locale du profil moins 3 mm de peau."""
    kind, wid, y0, y1 = p
    f = x_spar_av if kind == 'av' else x_spar_ar
    keep = []
    for iy in range(int((y0-Y0)/H), int((y1-Y0)/H)+1):
        y = Y0 + iy*H
        if not (y0 <= y <= y1): continue
        for g_ in (+1, -1):
            xl = wing_le(y); c = TE_X - xl; t = wing_t(y); zc_ = wz(y)
            xa = f(y)
            for ixx in range(int(xa/H), int((xa+wid)/H)+1):
                x = ixx*H
                if x < xa or x > xa+wid: continue
                th = naca(t, (x-xl)/c)*c - 3.0
                if th <= 2.0: continue
                for iz in range(int((zc_-th-Z0)/H), int((zc_+th-Z0)/H)+1):
                    z = Z0 + iz*H
                    if abs(z-zc_) > th: continue
                    keep.append(idx(ixx, int((g_*y-Y0)/H), iz))
    return np.array(keep, dtype=np.int64)

def vox_wingtank(p):
    """Cellule de bord d'attaque (D-box) : entre le BA et le longeron, dans le
    profil moins 3 mm de peau, 5 % de corde laisses au bec, puits de train evite."""
    y_in, y_out = p
    keep = []
    for iy in range(int((y_in-Y0)/H), int((y_out-Y0)/H)+1):
        y = Y0 + iy*H
        if not (y_in <= y <= y_out): continue
        for g_ in (+1, -1):
            yy = g_*y
            xl = wing_le(y); c = TE_X - xl; t = wing_t(y)
            zc_ = wz(y)
            x_a = xl + 0.05*c
            x_b = x_spar_av(y)
            if x_b <= x_a: continue
            for ixx in range(int(x_a/H), int(x_b/H)+1):
                x = ixx*H
                if x < x_a or x > x_b: continue
                th = naca(t, (x-xl)/c)*c - 3.0
                if th <= 2.0: continue
                if 1288 <= x <= 1378 and 172 <= y <= 228: continue      # puits de train
                for iz in range(int((zc_-th-Z0)/H), int((zc_+th-Z0)/H)+1):
                    z = Z0 + iz*H
                    if abs(z-zc_) > th: continue
                    keep.append(idx(ixx, int((yy-Y0)/H), iz))
    return np.array(keep, dtype=np.int64)

VOX = {'box': vox_box, 'cyl': vox_cyl, 'duct': vox_duct, 'tank': vox_tank,
       'prof': vox_prof, 'wingtank': vox_wingtank, 'spar': vox_spar}

def trim(v):
    ix = v//(NY*NZ); rest = v % (NY*NZ); iy = rest//NZ; iz = rest % NZ
    keep = [k for k in range(len(v)) if inside(ix[k]*H, Y0+iy[k]*H, Z0+iz[k]*H, 4.0)]
    return v[np.array(keep, dtype=int)] if keep else v[:0]

print('── voxelisation (pas %.0f mm) ──' % H, flush=True)
for it in I:
    v = np.unique(VOX[it['k']](it['p']))
    if it['chk'] == 'fit': v = trim(v)
    it['v'] = v
    it['vol'] = len(v)*H**3/1000.0
print('%d elements, %d voxels' % (len(I), sum(len(it['v']) for it in I)), flush=True)

clash = []
for a in range(len(I)):
    for b in range(a+1, len(I)):
        A, B = I[a], I[b]
        if B['n'] in A['cross'] or A['n'] in B['cross']: continue
        inter = np.intersect1d(A['v'], B['v'], assume_unique=True)
        if len(inter): clash.append((A['n'], B['n'], len(inter)*H**3/1000.0))
out = []
for it in I:
    if it['chk'] != 'strict': continue
    ii = it['v']
    ix = ii//(NY*NZ); rest = ii % (NY*NZ); iy = rest//NZ; iz = rest % NZ
    n_out, n_tot = 0, 0
    for k in range(0, len(ii), max(1, len(ii)//400)):
        n_tot += 1
        if not inside(ix[k]*H, Y0+iy[k]*H, Z0+iz[k]*H, 4.0): n_out += 1
    if n_out: out.append((it['n'], n_out, n_tot))
print('\n── interferences non declarees : %d ──' % len(clash))
for a, b, v in sorted(clash, key=lambda t: -t[2]):
    print('   %-26s / %-26s  %6.1f cm3' % (a, b, v))
print('── elements hors enveloppe : %d ──' % len(out))
for n, k, t in out: print('   %-26s  %d / %d echantillons' % (n, k, t))

tank = [it for it in I if it['k'] == 'tank'][0]
wtank = [it for it in I if it['k'] == 'wingtank'][0]
V_SEL = tank['vol']*0.90/1000
V_AIL = wtank['vol']*0.88/1000
M_SEL, M_AIL = V_SEL*810.0, V_AIL*810.0
print('\n── carburant ──')
print('   selle : %6.0f cm3 bruts, %.2f L utiles (-10 %%), %.0f g' % (tank['vol'], V_SEL, M_SEL))
print('   aile  : %6.0f cm3 bruts, %.2f L utiles (-12 %%), %.0f g' % (wtank['vol'], V_AIL, M_AIL))
print('   total : %.2f L, %.0f g' % (V_SEL+V_AIL, M_SEL+M_AIL))

def cloud(it, mass):
    ii = it['v']
    if len(ii) == 0: return None
    ix = ii//(NY*NZ); rest = ii % (NY*NZ); iy = rest//NZ; iz = rest % NZ
    return np.stack([ix*H, Y0+iy*H, Z0+iz*H, np.full(len(ii), mass/len(ii))], axis=1)

pts = [cloud(it, it['m']) for it in I]
FUEL_SEL = cloud(tank, M_SEL)
FUEL_AIL = cloud(wtank, M_AIL)

rows = []
for x in np.arange(10, LEN, 10.0):
    sec = section_poly(float(x), 30)
    per = sum(math.hypot(sec[i+1][0]-sec[i][0], sec[i+1][1]-sec[i][1]) for i in range(len(sec)-1))
    for gg in (1, -1):
        for y, z in sec: rows.append((x, gg*y, z, per))
rows = np.array(rows); rows[:, 3] *= SKIN_M/rows[:, 3].sum(); pts.append(rows)
SKIN_ROWS = rows

rows = []
for y in np.arange(0, Y_TIP, 10.0):
    c = chord(float(y))
    for t in np.linspace(0.02, 0.98, 14):
        xx = le_x(float(y)) + t*c
        for gg in (1, -1): rows.append((xx, gg*y, wz(float(y)), c))
rows = np.array(rows); rows[:, 3] *= WING_M/rows[:, 3].sum(); pts.append(rows)

rows = []
hy, hz = math.sin(math.radians(FIN_CANT)), math.cos(math.radians(FIN_CANT))
for s in np.linspace(0, 1, 18):
    cr = FIN_C_ROOT + (FIN_C_TIP-FIN_C_ROOT)*s
    y0, z0 = fin_root(FIN_X_ROOT + 0.5*cr)
    for t in np.linspace(0.02, 0.98, 8):
        for gg in (1, -1):
            rows.append((FIN_X_ROOT + FIN_H*s*math.tan(math.radians(FIN_SWEEP)) + t*cr,
                         gg*(y0+FIN_H*s*hy), z0+FIN_H*s*hz, cr))
rows = np.array(rows); rows[:, 3] *= FIN_M/rows[:, 3].sum(); pts.append(rows)

fr = SKIN_ROWS.copy(); fr[:, 3] *= FINISH_M/fr[:, 3].sum(); pts.append(fr)

def bilan(P):
    m = P[:, 3].sum()
    cg = (P[:, :3]*P[:, 3:4]).sum(axis=0)/m
    d = (P[:, :3]-cg)/1000.0; w = P[:, 3]/1000.0
    return (m, cg, (w*(d[:,1]**2+d[:,2]**2)).sum(), (w*(d[:,0]**2+d[:,2]**2)).sum(),
            (w*(d[:,0]**2+d[:,1]**2)).sum(), (w*d[:,0]*d[:,2]).sum())

P_DRY = np.concatenate([p for p in pts if p is not None])
CAS = {'a vide': P_DRY,
       'selle pleine': np.concatenate([P_DRY, FUEL_SEL]),
       'selle + aile': np.concatenate([P_DRY, FUEL_SEL, FUEL_AIL])}

LAM = C_TIP/C_ROOT_AX
MAC = (2/3)*C_ROOT_AX*(1+LAM+LAM**2)/(1+LAM)
Y_MAC = (2*Y_TIP/6)*(1+2*LAM)/(1+LAM)
X_MAC = LE_AX + Y_MAC*TAN_S
FOYER = 1306.6                      # MESURE en CFD Phoenix (ajustement 0-12 deg)

print('\n── masse, centrage, inerties  (foyer CFD %.1f mm, MAC %.1f, BA de MAC %.1f) ──'
      % (FOYER, MAC, X_MAC))
print('%-14s %8s %9s %8s %8s %8s %8s %9s' %
      ('', 'masse g', 'CG mm', 'marge %', 'z CG', 'Ixx', 'Iyy', 'Izz / Ixz'))
res = {}
for lab in ('a vide', 'selle pleine', 'selle + aile'):
    m, cg, Ixx, Iyy, Izz, Ixz = bilan(CAS[lab]); res[lab] = (m, cg, Ixx, Iyy, Izz, Ixz)
    print('%-14s %8.0f %9.1f %8.2f %8.1f %8.4f %8.4f %6.4f / %+.4f'
          % (lab, m, cg[0], 100*(FOYER-cg[0])/MAC, cg[2], Ixx, Iyy, Izz, Ixz))
print('CG lateral %.2f mm' % res['selle pleine'][1][1])

T_INST, CMD, CZD, CMD0 = 112.0, 0.0071, -0.0219, 0.01038
print('\n── remplissage des cellules d\'aile : balayage ──')
print('%6s %8s %9s %8s %7s %9s %11s %9s' %
      ('aile', 'masse g', 'CG mm', 'marge %', 'T/W', 'autonomie', 'elevon 18°', 'Ixx'))
import numpy as _np
for frac in (0.0, 0.25, 0.5, 0.75, 1.0):
    if frac == 0.0:
        P = _np.concatenate([P_DRY, FUEL_SEL])
    else:
        FA = FUEL_AIL.copy(); FA[:, 3] *= frac
        P = _np.concatenate([P_DRY, FUEL_SEL, FA])
    m, cg, Ixx, Iyy, Izz, Ixz = bilan(P)
    W = m/1000*9.81
    fuel = M_SEL + frac*M_AIL
    # elevon necessaire a 18 deg, Cm transporte du point de post-traitement au CG
    CN18, CM18_post, CZ18 = 0.842, -0.137, 0.809
    cm18 = CM18_post + CN18*(cg[0]-1191.5)/719.6
    cmd = (0.083 + (-0.175)*(cg[0]-1191.5)/719.6)/8.0
    print('%5.0f %% %8.0f %9.1f %8.2f %7.2f %7.1f min %10.1f° %9.4f'
          % (100*frac, m, cg[0], 100*(FOYER-cg[0])/MAC, T_INST/W, fuel/440.0,
             -cm18/cmd, Ixx))
print('\n── performances ──')
for lab in ('selle pleine', 'selle + aile'):
    m = res[lab][0]; W = m/1000*9.81
    fuel = M_SEL if lab == 'selle pleine' else M_SEL+M_AIL
    print('   %-13s  masse %5.0f g  T/W %.2f  charge alaire %.1f g/dm2  autonomie %.1f min'
          % (lab, m, T_INST/W, m/87.8, fuel/440.0))
np.save(_os.path.join(_GEO, 'implantation_Phoenix', 'nuage_Phoenix.npy'), CAS['selle + aile'])
with open(_os.path.join(_GEO, 'implantation_Phoenix', 'inerties_Phoenix.txt'), 'w') as f:
    for lab in CAS:
        m, cg, Ixx, Iyy, Izz, Ixz = res[lab]
        f.write('%s m=%.0f cg=%.1f,%.2f,%.1f Ixx=%.4f Iyy=%.4f Izz=%.4f Ixz=%+.4f\n'
                % (lab, m, cg[0], cg[1], cg[2], Ixx, Iyy, Izz, Ixz))
print('\nnuage %d points' % len(CAS['selle + aile']))
