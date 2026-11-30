#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Raideurs, masses et inerties de section de l'aile Phoenix, par drapage."""
import math
from geom import *

# ─── materiaux (carbone/epoxy, Vf ~0,5) ───
E_UD, E_0_90, E_45 = 135e3, 58e3, 16e3        # MPa
G_0_90, G_45       = 4.5e3, 24e3              # MPa
T_PLI, M_PLI       = 0.25, 0.380              # mm, kg/m2 (tissu 200 g + resine)
RHO_CORE           = 52e-9                    # kg/mm3 (Rohacell 51)
RHO_UD             = 1.55e-6                  # kg/mm3

DRAPAGES = {
 'D1 minimum':  dict(n_45=1, n_090=0, core=2.0, cap_w=25.0, cap_t=0.30, n_web=1),
 'D2 standard': dict(n_45=1, n_090=1, core=3.0, cap_w=25.0, cap_t=0.60, n_web=2),
 'D3 raide':    dict(n_45=2, n_090=1, core=3.0, cap_w=30.0, cap_t=1.00, n_web=2),
 'D4 tres raide':dict(n_45=3, n_090=1, core=4.0, cap_w=35.0, cap_t=1.50, n_web=3),
}

def peau(d):
    """Retourne (Gt, Et, masse surfacique) d'une face de peau, par mm de largeur."""
    Gt = d['n_45']*T_PLI*G_45 + d['n_090']*T_PLI*G_0_90
    Et = d['n_45']*T_PLI*E_45 + d['n_090']*T_PLI*E_0_90
    ms = (d['n_45']+d['n_090'])*M_PLI*1e-6 + d['core']*RHO_CORE     # kg/mm2
    return Gt, Et, ms

def props(y, d, fuel_frac=0.0):
    s = section(y) ; Gt, Et, ms_f = peau(d)
    Gt_web = d['n_web']*T_PLI*G_45
    # ─ GJ : cellule fermee principale, Bredt ; integrale ds/(Gt) ─
    ds_Gt = 2*s['s_len']/Gt + s['ha']/Gt_web + s['hb']/Gt_web
    GJ_main = 4*s['A_cell']**2/ds_Gt                                  # N.mm2
    # ─ cellule de bord d'attaque, en parallele (approx. deux cellules decouplees) ─
    ds_Gt_n = s['n_len']/Gt*2 + s['ha']/Gt_web
    GJ_nose = 4*s['A_nose']**2/ds_Gt_n if s['A_nose'] > 0 else 0.0
    # ─ EI : semelles + peaux, autour de l'axe neutre (z = mi-epaisseur) ─
    A_cap = d['cap_w']*d['cap_t']
    EI = 2*E_UD*A_cap*(s['ha']/2)**2
    EI += 2*Et*s['s_len']*(s['ha']/2*0.55)**2      # peaux du caisson, bras reduit
    # ─ masses lineiques (kg/mm) et position du CG en % de corde ─
    # items = (masse lineique kg/mm, x1, x2) ; x1==x2 -> masse ponctuelle
    items = []
    items.append((ms_f*2*s['s_len'], s['sa']*s['c'], s['sb']*s['c']))   # peaux du caisson
    items.append((ms_f*2*s['n_len'], s['xl']-s['xl'], s['sa']*s['c']))  # peaux du bec
    items.append((2*A_cap*RHO_UD,    s['sa']*s['c'], s['sa']*s['c']))   # semelles
    m_web = d['n_web']*T_PLI*1.55e-6
    items.append((m_web*s['ha'], s['sa']*s['c'], s['sa']*s['c']))       # ame avant
    items.append((m_web*s['hb'], s['sb']*s['c'], s['sb']*s['c']))       # ame arriere
    if 130.0 <= y <= 686.0:                                             # elevon, coque
        items.append((ms_f*2*s['c']*(1.0-HINGE)*1.05, HINGE*s['c'], s['c']))
    if 118.0 <= y <= 340.0 and fuel_frac > 0:                           # carburant de bec
        items.append((s['A_nose']*0.80*fuel_frac*0.81e-6, 0.05*s['c'], s['sa']*s['c']))
    m = sum(i[0] for i in items)
    x_cg = sum(i[0]*0.5*(i[1]+i[2]) for i in items)/m
    return dict(sec=s, GJ=GJ_main+GJ_nose, GJ_main=GJ_main, EI=EI, m=m, x_cg=x_cg,
                items=items)

def inertie_ea(y, d, x_ea_rat, fuel_frac=0.0):
    """Inertie de tangage par unite d'envergure autour de l'axe elastique."""
    p = props(y, d, fuel_frac) ; s = p['sec'] ; x_ea = x_ea_rat*s['c']
    I = 0.0
    for m_i, x1, x2 in p['items']:
        if abs(x2-x1) < 1e-9:
            I += m_i*(x1-x_ea)**2                      # masse ponctuelle
        else:
            a1, a2 = x1-x_ea, x2-x_ea                  # bande uniforme : integrale exacte
            I += m_i*(a2**3 - a1**3)/(3.0*(x2-x1))
    return I, p

if __name__ == '__main__':
    for nm, d in DRAPAGES.items():
        Gt, Et, ms = peau(d)
        print('%-15s Gt %5.0f N/mm  peau %.3f kg/m2/face  semelle %.1f mm2'
              % (nm, Gt, ms*1e6, d['cap_w']*d['cap_t']))
    print()
    d = DRAPAGES['D2 standard']
    print('D2 standard :')
    print('   y    GJ (N.m2)  dont bec   EI (N.m2)   m (g/mm)  x_cg %%c  (vide)')
    for y in (110, 200, 300, 420, 550, 700):
        p = props(float(y), d, 0.0)
        p['Ia'] = inertie_ea(float(y), d, 0.35, 0.0)[0]
        print('  %3d   %8.1f  %7.1f   %9.1f    %.4f    %4.1f %%'
              % (y, p['GJ']/1e6, (p['GJ']-p['GJ_main'])/1e6, p['EI']/1e6,
                 p['m']*1000, p['x_cg']/p['sec']['c']*100))
    print('\n   masse d un panneau (y 110-700), vide / plein :')
    for ff in (0.0, 1.0):
        tot = 0.0
        for i in range(590):
            tot += props(110.5+i, d, ff)['m']
        print('     %3.0f %% : %.0f g par panneau' % (ff*100, tot*1000))
