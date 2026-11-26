#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Marquage des zones : decoupe les disques de condition aux limites hors du
corps et les ecrit comme solides nommes dans le meme fichier STL.

  solid corps        -> paroi, mur
  solid engine_face  -> x = X_FACE, sortie de l'admission (debit impose)
  solid jet_inlet    -> x = X_JET,  entree de la veine chaude (jet impose)

Usage : marque.py <stl> <sortie> [X_FACE] [X_JET]
Un triangle appartient a un plan si ses trois sommets y sont a moins de TOL,
et si sa normale est axiale a moins de 1 degre : un triangle de paroi qui
effleure le plan n'est donc jamais capture.
"""
import sys, math

TOL = 0.02          # mm
NTOL = math.cos(math.radians(1.0))

def tris(path):
    n = None; v = []
    with open(path) as f:
        for ln in f:
            s = ln.strip()
            if s.startswith('facet normal'):
                p = s.split(); n = (float(p[2]), float(p[3]), float(p[4])); v = []
            elif s.startswith('vertex'):
                p = s.split(); v.append((float(p[1]), float(p[2]), float(p[3])))
            elif s.startswith('endfacet'):
                yield n, v

def area(v):
    (ax,ay,az),(bx,by,bz),(cx,cy,cz) = v
    ux,uy,uz = bx-ax, by-ay, bz-az
    wx,wy,wz = cx-ax, cy-ay, cz-az
    nx,ny,nz = uy*wz-uz*wy, uz*wx-ux*wz, ux*wy-uy*wx
    return 0.5*math.sqrt(nx*nx+ny*ny+nz*nz)

def main():
    src, dst = sys.argv[1], sys.argv[2]
    xf = float(sys.argv[3]) if len(sys.argv) > 3 else 1375.0
    xj = float(sys.argv[4]) if len(sys.argv) > 4 else 1610.0
    groups = {'corps': [], 'engine_face': [], 'jet_inlet': []}
    for n, v in tris(src):
        if abs(n[0]) >= NTOL:
            if all(abs(p[0]-xf) < TOL for p in v):
                groups['engine_face'].append((n, v)); continue
            if all(abs(p[0]-xj) < TOL for p in v):
                groups['jet_inlet'].append((n, v)); continue
        groups['corps'].append((n, v))

    with open(dst, 'w') as f:
        for name in ('corps', 'engine_face', 'jet_inlet'):
            g = groups[name]
            f.write('solid %s\n' % name)
            for n, v in g:
                f.write(' facet normal %.4f %.4f %.4f\n  outer loop\n' % n)
                for p in v:
                    f.write('   vertex %.4f %.4f %.4f\n' % p)
                f.write('  endloop\n endfacet\n')
            f.write('endsolid %s\n' % name)

    for name in ('corps', 'engine_face', 'jet_inlet'):
        g = groups[name]
        a = sum(area(v) for _, v in g)
        extra = ''
        if name != 'corps' and g:
            extra = '   -> Ø%.1f mm' % (2*math.sqrt(a/math.pi))
            xs = set(round(p[0], 3) for _, v in g for p in v)
            extra += '   x = %s' % ('/'.join('%.1f' % x for x in sorted(xs)))
        print('%-12s %6d facettes   %10.1f mm2%s' % (name, len(g), a, extra))

main()
