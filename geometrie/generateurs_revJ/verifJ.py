#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Controle du corps CFD : etancheite, disques de patch, et CONNECTIVITE reelle
(l'air peut-il aller de l'exterieur a engine_face, et des ouies a la baie ?)."""
import sys, math
import numpy as np
import trimesh
from scipy import ndimage

PATH = sys.argv[1]
m = trimesh.load(PATH, process=True)
print('triangles %d   watertight %s   volume %.0f cm3   aire %.0f cm2'
      % (len(m.faces), m.is_watertight, m.volume/1000, m.area/100))
print('composantes connexes : %d   euler %d' % (len(m.split(only_watertight=False)), m.euler_number))
b = m.bounds
print('encombrement x %.1f..%.1f  y %.1f..%.1f  z %.1f..%.1f'
      % (b[0][0], b[1][0], b[0][1], b[1][1], b[0][2], b[1][2]))

# ── disques de patch : triangles de normale +-x a une station donnee ──
def disc(x0, tol=0.6):
    n = m.face_normals; c = m.triangles_center
    s = (np.abs(np.abs(n[:, 0]) - 1.0) < 1e-3) & (np.abs(c[:, 0] - x0) < tol)
    if not s.any(): return 0.0, 0, None
    a = m.area_faces[s].sum()
    pts = m.triangles[s].reshape(-1, 3)
    r = np.sqrt(pts[:, 1]**2 + pts[:, 2]**2).max()
    return a, int(s.sum()), r

for x0, nom in ((1375.0, 'engine_face'), (1610.0, 'jet_inlet')):
    a, n, r = disc(x0)
    print('%-12s x %.0f : %d facettes, aire %.1f mm2, Ø equivalent %.1f mm, r_max %.1f'
          % (nom, x0, n, a, 2*math.sqrt(a/math.pi) if a else 0, r if r else 0))

# ── voxelisation + remplissage par diffusion depuis l'infini ──
H = 6.0
lo = np.array([-120.0, -780.0, -340.0]); hi = np.array([2120.0, 780.0, 420.0])
dims = ((hi - lo) / H).astype(int) + 1
print('\ngrille %s (%.1f M voxels)' % (dims, dims.prod()/1e6))
vg = m.voxelized(pitch=H).fill()
occ = np.zeros(dims, dtype=bool)
idx = ((vg.points - lo) / H).round().astype(int)
ok = np.all((idx >= 0) & (idx < dims), axis=1)
occ[idx[ok, 0], idx[ok, 1], idx[ok, 2]] = True
print('voxels solides %d  (%.0f cm3)' % (occ.sum(), occ.sum()*H**3/1000))

free = ~occ
lab, n = ndimage.label(free)
print('regions de vide : %d' % n)
seed = lab[0, 0, 0]
def at(x, y, z):
    i = ((np.array([x, y, z]) - lo) / H).round().astype(int)
    return lab[i[0], i[1], i[2]], occ[i[0], i[1], i[2]]

TESTS = [('amont (reference)',      -60.0,   0.0,   0.0),
         ('bouche droite x 660',     660.0, 101.0, -51.0),
         ('conduit x 760 droit',     760.0, 100.0, -49.0),
         ('conduit x 900 droit',     900.0,  81.0, -37.0),
         ('conduit x 1100 droit',   1100.0,  43.0, -13.0),
         ('fusion x 1260',          1260.0,  20.0,  -1.0),
         ('conduit O82 x 1340',     1340.0,   0.0,   0.0),
         ('juste devant engine_face',1371.0,  0.0,  20.0),
         ('bouche gauche x 660',     660.0,-101.0, -51.0),
         ('conduit x 900 gauche',    900.0, -81.0, -37.0),
         ('juste devant jet_inlet',  1614.0,  0.0,   0.0),
         ('tube x 1800',            1800.0,   0.0,  10.0),
         ('sortie tuyere',          1994.0,   0.0,   0.0),
         ('baie x 1450 haut',       1450.0,  70.0,  45.0),
         ('baie x 1500 bas',        1500.0,  60.0, -55.0),
         ('baie x 1700',            1700.0,  70.0,  20.0),
         ('annulaire de culot',     1990.0,   0.0,  54.0),
         ('bouche ecope dorsale',   1386.0,  50.0,  85.0),
         ('bouche ecope ventrale',  1406.0,   0.0,-104.0),
         ('ouie dorsale droite',    1465.0,  50.0,  68.0),
         ('ouie ventrale',          1485.0,   0.0, -89.0)]
print('\n%-26s %10s %8s %s' % ('point', 'region', 'solide', 'relie a l\'exterieur'))
bad = []
for nom, x, y, z in TESTS:
    l, o = at(x, y, z)
    rel = 'SOLIDE' if o else ('oui' if l == seed else 'NON (region %d)' % l)
    print('%-26s %10d %8s %s' % (nom, l, o, rel))
    if o or (l != seed): bad.append(nom)
print('\n%s' % ('TOUS LES POINTS SONT RELIES A L\'EXTERIEUR' if not bad
                else 'PROBLEME sur : ' + ', '.join(bad)))
