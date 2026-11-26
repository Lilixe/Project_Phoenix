#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Revision J — surfaces de mesure nommees (format des exports rev D).

Differences avec la revision H :
  - bouche PLAQUEE : une partie de la section caret est masquee par le flanc, donc
    le patch inlet_* est rabattu sur la peau la ou il serait dans le solide ;
  - tuyere DIRECTE : alesage Ø52 -> Ø53, pas d'annulaire d'echappement ;
  - ecopes d'ouie LEGERES (14 mm) : plans de bouche d'ecope ajoutes.
"""
import os, sys, math, json
# --- chemins resolus par rapport au depot (voir GIT.md) ---
import os as _os
_ICI = _os.path.dirname(_os.path.abspath(__file__))
_GEO = _os.path.dirname(_ICI)   # dossier geometrie/
sys.path.insert(0, _GEO)
import numpy as np
from geomE import fuse_at, N_SECT, LEN
from cfdE_params import (MDOT_AIR, MDOT_JET, T_JET, X_LIP, X_INLET, X_FACE, X_JET,
                         X_FW, X_TUBE0, X_EXIT, R_FACE, R_JET, R_SHIELD, DUCT_R,
                         SKIN, VENTS)

VARF = sys.argv[1] if len(sys.argv) > 1 else 'directe'

# ─── geometrie de la revision J ───
DUCT_PATH = [(640.0, 101.0, -52.0), (700.0, 104.0, -51.0), (770.0, 100.0, -48.0),
             (840.0, 92.0, -43.0), (910.0, 80.0, -36.0), (980.0, 66.0, -28.0),
             (1050.0, 53.0, -20.0), (1110.0, 42.0, -12.0), (1160.0, 33.0, -5.0),
             (1210.0, 29.0, -2.0)]
CARET_A, CARET_B, CARET_N, CARET_CANT, X_ROUND = 29.6, 33.8, 4.0, 12.0, 860.0
X_BRANCH1, X_MERGE1 = 1210.0, 1300.0
SC_H, SC_DEG, SC_T = 14.0, 9.0, 2.0

if VARF == 'directe':
    TUBE_OUT = [(X_JET, 29.0), (1700.0, 29.2), (1850.0, 29.4), (2000.0, 29.5)]
else:
    TUBE_OUT = [(1635.0, 56.0), (1840.0, 56.0), (1890.0, 52.0), (1940.0, 48.5), (2000.0, 46.0)]
TUBE_IN = [(x, r - 3.0) for x, r in TUBE_OUT]


def lerp(tab, x):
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
    return lerp(DUCT_PATH, x)

def caret_t(x):
    return min(max((x - 620.0) / (X_ROUND - 620.0), 0.0), 1.0)

def caret_pts(x, g, n=72):
    t = caret_t(x); ya, za = duct_axis(x)
    a = CARET_A + (DUCT_R - CARET_A) * t
    b = CARET_B + (DUCT_R - CARET_B) * t
    nn = CARET_N + (2.0 - CARET_N) * t
    cant = math.radians(CARET_CANT * (1.0 - t))
    out = []
    for k in range(n):
        th = 2 * math.pi * k / n
        c_, s_ = math.cos(th), math.sin(th)
        yy = a * math.copysign(abs(c_) ** (2.0 / nn), c_)
        zz = b * math.copysign(abs(s_) ** (2.0 / nn), s_)
        yy += zz * math.tan(cant)
        out.append((g * (ya + yy), za + zz))
    return out

def inside_fus(x, y, z):
    """Le point (y, z) est-il dans la section de fuselage a l'abscisse x ?"""
    w, zb, zt, zc = fuse_at(x)
    if abs(y) >= w: return False
    s = abs(y) / w
    return (zb + (zc - zb) * s ** N_SECT) <= z <= (zt + (zc - zt) * s ** N_SECT)

def clip_to_skin(x, yc, zc_, y, z):
    """Ramene (y, z) sur la peau en suivant la droite (yc,zc_)->(y,z) si le point
    est dans le solide. Le centre de bouche est, lui, a l'exterieur."""
    if not inside_fus(x, y, z): return y, z
    lo, hi = 0.0, 1.0          # lo = centre (dehors), hi = point (dedans)
    for _ in range(40):
        m = 0.5 * (lo + hi)
        ym, zm = yc + (y - yc) * m, zc_ + (z - zc_) * m
        if inside_fus(x, ym, zm): hi = m
        else: lo = m
    return yc + (y - yc) * lo, zc_ + (z - zc_) * lo

OUT = _os.path.join(_GEO, 'jet_revJ_CFD')
_os.makedirs(OUT, exist_ok=True)
F = []
def tri_add(name, tris): F.append((name, tris))

def disc(name, x, yc, zc, r, n=64):
    t = []
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        t.append([(x, yc, zc),
                  (x, yc + r * math.cos(a0), zc + r * math.sin(a0)),
                  (x, yc + r * math.cos(a1), zc + r * math.sin(a1))])
    tri_add(name, t)
    return math.pi * r * r

def annulus(name, x, r_in, r_out, n=72):
    t = []
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        p0 = (x, r_in * math.cos(a0), r_in * math.sin(a0))
        p1 = (x, r_in * math.cos(a1), r_in * math.sin(a1))
        q0 = (x, r_out * math.cos(a0), r_out * math.sin(a0))
        q1 = (x, r_out * math.cos(a1), r_out * math.sin(a1))
        t += [[p0, q0, q1], [p0, q1, p1]]
    tri_add(name, t)
    return math.pi * (r_out ** 2 - r_in ** 2)

def sect_pts(x, inset, m=28):
    w, zb, zt, zc = fuse_at(x)
    wi, zti, zbi = w - inset, zt - inset, zb + inset
    pts = []
    for k in range(m + 1):
        s = k / m; pts.append((wi * s, zti + (zc - zti) * s ** N_SECT))
    for k in range(1, m + 1):
        s = 1.0 - k / m; pts.append((wi * s, zbi + (zc - zbi) * s ** N_SECT))
    return pts + [(-y, z) for y, z in reversed(pts[1:-1])]

def bay_section(name, x, r_blk):
    pts = sect_pts(x, SKIN)
    t = []; area = 0.0
    n = len(pts)
    for k in range(n):
        y0, z0 = pts[k]; y1, z1 = pts[(k + 1) % n]
        r0 = math.hypot(y0, z0); r1 = math.hypot(y1, z1)
        if r0 < r_blk or r1 < r_blk: continue
        a0 = math.atan2(z0, y0); a1 = math.atan2(z1, y1)
        p0 = (x, r_blk * math.cos(a0), r_blk * math.sin(a0))
        p1 = (x, r_blk * math.cos(a1), r_blk * math.sin(a1))
        t += [[p0, (x, y0, z0), (x, y1, z1)], [p0, (x, y1, z1), p1]]
        area += 0.5 * abs(y0 * z1 - y1 * z0) - 0.5 * r_blk * r_blk * abs(math.sin(a1 - a0))
    tri_add(name, t)
    return area

def surf_z(x, y, side, off):
    w, zb, zt, zc = fuse_at(x)
    s_ = min(abs(y) / w, 1.0)
    z = (zt + (zc - zt) * s_ ** N_SECT) if side == 'top' else (zb + (zc - zb) * s_ ** N_SECT)
    return z + (off if side == 'top' else -off)

def scoop_mouth(name, side, x0, x1, ya, yb, free):
    """Plan de bouche d'ecope, a x = x0 - 14 (entree de la hotte)."""
    xm = x0 - 14.0
    ys = [ya - 3 + (yb + 3 - (ya - 3)) * k / 10 for k in range(11)]
    t = []; A = 0.0
    for k in range(len(ys) - 1):
        y0_, y1_ = ys[k], ys[k + 1]
        P = [(xm, y0_, surf_z(xm, y0_, side, 0.0)), (xm, y1_, surf_z(xm, y1_, side, 0.0)),
             (xm, y1_, surf_z(xm, y1_, side, SC_H - SC_T)),
             (xm, y0_, surf_z(xm, y0_, side, SC_H - SC_T))]
        for tri in ([P[0], P[1], P[2]], [P[0], P[2], P[3]]):
            t.append(tri)
            u = np.array(tri[1]) - np.array(tri[0]); v = np.array(tri[2]) - np.array(tri[0])
            A += 0.5 * np.linalg.norm(np.cross(u, v))
    tri_add(name, t)
    return A

def vent_surface(name, side, x0, x1, ya, yb, free):
    yc = 0.5 * (ya + yb); hw = 0.5 * (yb - ya) * free
    nx, ny = 14, 8
    def P(x, y):
        w, zb, zt, zc = fuse_at(x)
        s = min(abs(y) / (w - SKIN), 1.0)
        z = (zt - SKIN) + (zc - (zt - SKIN)) * s ** N_SECT if side == 'top' \
            else (zb + SKIN) + (zc - (zb + SKIN)) * s ** N_SECT
        return (x, y, z + (-5.0 if side == 'top' else 5.0))
    t = []; area = 0.0
    for i in range(nx):
        for j in range(ny):
            xa = x0 + (x1 - x0) * i / nx; xb = x0 + (x1 - x0) * (i + 1) / nx
            ja = yc - hw + 2 * hw * j / ny; jb = yc - hw + 2 * hw * (j + 1) / ny
            A_, B_, C_, D_ = P(xa, ja), P(xb, ja), P(xb, jb), P(xa, jb)
            for tri in ([A_, B_, C_], [A_, C_, D_]):
                t.append(tri)
                u = np.array(tri[1]) - np.array(tri[0]); v = np.array(tri[2]) - np.array(tri[0])
                area += 0.5 * np.linalg.norm(np.cross(u, v))
    tri_add(name, t)
    return area

def inlet_patch(name, x, g):
    """Plan de bouche, RABATTU SUR LA PEAU la ou la section caret est masquee par
    le fuselage (revision J : la bouche est plaquee, 8 % de la section est dans le
    solide). L'aire rendue est donc l'aire REELLEMENT ouverte."""
    pts = caret_pts(x, g)
    yc = sum(p[0] for p in pts) / len(pts); zc_ = sum(p[1] for p in pts) / len(pts)
    assert not inside_fus(x, yc, zc_), 'centre de bouche dans le solide'
    pts = [clip_to_skin(x, yc, zc_, py, pz) for py, pz in pts]
    t = []; A = 0.0
    for k in range(len(pts)):
        p0 = pts[k]; p1 = pts[(k + 1) % len(pts)]
        t.append([(x, yc, zc_), (x, p0[0], p0[1]), (x, p1[0], p1[1])])
        A += 0.5 * abs((p0[0] - yc) * (p1[1] - zc_) - (p1[0] - yc) * (p0[1] - zc_))
    tri_add(name, t)
    return A

def merge_patch(name, x):
    tt = min(max((x - X_BRANCH1) / (X_MERGE1 - X_BRANCH1), 0.0), 1.0)
    a = 2 * DUCT_R + (R_FACE - 2 * DUCT_R) * tt
    b = (math.pi * R_FACE ** 2) / (math.pi * a)
    zc_ = -2.0 + 2.0 * tt
    n = 56; t_ = []
    for k in range(n):
        th0, th1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        t_.append([(x, 0, zc_), (x, a * math.cos(th0), zc_ + b * math.sin(th0)),
                   (x, a * math.cos(th1), zc_ + b * math.sin(th1))])
    tri_add(name, t_)
    return math.pi * a * b

def tin(x):
    for i in range(len(TUBE_IN) - 1):
        if TUBE_IN[i][0] <= x <= TUBE_IN[i + 1][0]:
            f = (x - TUBE_IN[i][0]) / (TUBE_IN[i + 1][0] - TUBE_IN[i][0])
            return TUBE_IN[i][1] + f * (TUBE_IN[i + 1][1] - TUBE_IN[i][1])
    return TUBE_IN[-1][1]

# ─── surfaces ───
S = {}
S['inlet_d'] = inlet_patch('inlet_d', X_INLET, +1)
S['inlet_g'] = inlet_patch('inlet_g', X_INLET, -1)
S['sortie_tuyau'] = disc('sortie_tuyau', 1990.0, 0.0, 0.0, tin(1990.0))
S['veine_x1700'] = disc('veine_x1700', 1700.0, 0.0, 0.0, tin(1700.0))
S['veine_x1900'] = disc('veine_x1900', 1900.0, 0.0, 0.0, tin(1900.0))
if VARF != 'directe':
    S['annulaire_secondaire'] = annulus('annulaire_secondaire', 1622.0, 26.5, 53.5)
R_BASE = TUBE_OUT[-1][1] + 0.4
S['sortie_baie'] = bay_section('sortie_baie', 1994.0, R_BASE)
for nm, sd, x0, x1, y0_, y1_, fr in VENTS:
    S['vent_' + nm] = vent_surface('vent_' + nm, sd, x0, x1, y0_, y1_, fr)
    S['bouche_ecope_' + nm] = scoop_mouth('bouche_ecope_' + nm, sd, x0, x1, y0_, y1_, fr)
for x in (1210.0, 1255.0, 1300.0, 1340.0):
    S['fusion_x%d' % int(x)] = merge_patch('fusion_x%d' % int(x), x)
for x in (1580.0, 1600.0, 1700.0, 1800.0, 1900.0):
    rb_ = R_SHIELD if x < 1616.0 else (tin(x) + 3.0 if VARF == 'directe' else
          (56.0 if x < 1860 else 50.0))
    S['gaine_x%d' % int(x)] = bay_section('gaine_x%d' % int(x), x, rb_ + 1.0)

path = os.path.join(OUT, 'jet_revJ_CFD_ouvertures.stl')
with open(path, 'w') as f:
    for name, tris in F:
        f.write('solid %s\n' % name)
        for t in tris:
            a = np.array(t[1]) - np.array(t[0]); b = np.array(t[2]) - np.array(t[0])
            n = np.cross(a, b); L = np.linalg.norm(n)
            n = n / L if L > 0 else np.array([1.0, 0, 0])
            f.write(' facet normal %.6f %.6f %.6f\n  outer loop\n' % tuple(n))
            for p in t: f.write('   vertex %.4f %.4f %.4f\n' % tuple(p))
            f.write('  endloop\n endfacet\n')
        f.write('endsolid %s\n' % name)
print('ouvertures : %d surfaces, %.0f Ko' % (len(F), os.path.getsize(path) / 1024))
for k, v in S.items(): print('   %-26s %8.1f mm2' % (k, v))
json.dump({k: round(v, 1) for k, v in S.items()},
          open(os.path.join(OUT, '_airesJ.json'), 'w'), indent=1)
