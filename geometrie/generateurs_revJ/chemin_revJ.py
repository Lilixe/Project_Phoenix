import sys, numpy as np, trimesh
m = trimesh.load(sys.argv[1], process=True)
def path(pts, n=60):
    P = []
    for a, b in zip(pts[:-1], pts[1:]):
        for k in range(n):
            t = k/n
            P.append([a[i] + (b[i]-a[i])*t for i in range(3)])
    P.append(pts[-1])
    return np.array(P)

CAS = {
 'bouche droite -> face' : [(560,101,-52),(640,101,-52),(700,104,-51),(770,100,-48),
                            (840,92,-43),(910,80,-36),(980,66,-28),(1050,53,-20),
                            (1110,42,-12),(1160,33,-5),(1210,29,-2),(1260,20,-1),
                            (1340,0,0),(1372,0,10)],
 'bouche gauche -> face' : [(560,-101,-52),(640,-101,-52),(700,-104,-51),(770,-100,-48),
                            (840,-92,-43),(910,-80,-36),(980,-66,-28),(1050,-53,-20),
                            (1110,-42,-12),(1160,-33,-5),(1210,-29,-2),(1260,-20,-1),
                            (1340,0,0),(1372,0,10)],
 'jet -> sortie'         : [(1614,0,0),(1700,0,0),(1850,0,0),(1998,0,0),(2040,0,0)],
 'baie -> culot'         : [(1450,70,45),(1550,70,30),(1650,70,20),(1800,70,10),
                            (1960,55,5),(2010,55,5)],
 'ecope dorsale droite'  : [(1360,50,86),(1392,50,84),(1420,50,80),(1440,50,74),(1450,50,62)],
 'ecope ventrale'        : [(1380,0,-106),(1404,0,-104),(1430,0,-101),(1455,0,-96),(1470,0,-86)],
}
for nom, pts in CAS.items():
    P = path(pts)
    ins = m.contains(P)
    bad = np.where(ins)[0]
    print('%-22s %4d points, %d dans le solide' % (nom, len(P), len(bad)))
    if len(bad):
        for i in bad[:6]:
            print('      bloque a (%.0f, %.0f, %.0f)' % tuple(P[i]))
    else:
        print('      chemin libre de la bouche a la baie')
