"""Débits d'air à travers les surfaces de mesure de jet_revD_CFD_ouvertures.stl (ouïes, entrées d'air)."""

import pathlib  # chemins des fichiers

import numpy as np    # calcul numérique
import pyvista as pv  # sondage des champs

from outils.stl import lire_regions  # lecture du STL à plusieurs régions


def debits_ouvertures(fluide, dossier_geometrie, demi_avion, prefixes=("vent_", "bleed_", "inlet_")):
    """Débit entrant (kg/s) par chaque surface de mesure, et total des ouïes (vent_*, bleed_*) pour l'avion entier.

    Les surfaces sont dans jet_revD_CFD_ouvertures.stl, à côté du STL de la géométrie (en mm) ; la vitesse et la masse
    volumique y sont sondées au centre de chaque triangle. Le flux est compté vers l'intérieur du fuselage pour les
    ouïes, vers l'arrière pour les entrées d'air (inlet_d, inlet_g).
    En demi-avion, seul le côté y > 0 est calculé : les surfaces de gauche sont absentes, une surface à cheval sur
    le plan de symétrie compte double, et le total compte les ouïes de gauche comme celles de droite.
    Renvoie ({}, None) si la géométrie n'a pas de surfaces de mesure.
    """
    fichier = pathlib.Path(dossier_geometrie) / "jet_revD_CFD_ouvertures.stl"
    surfaces = {n: t * 1e-3 for n, t in lire_regions(fichier).items() if n.startswith(prefixes)} \
        if fichier.exists() else {}
    debits, total = {}, None
    for nom, tri in surfaces.items():
        centres = tri.mean(axis=1)
        facteur = 1
        if demi_avion:
            if (centres[:, 1] <= 0).all():
                continue  # côté gauche, hors du domaine calculé
            facteur = 2 if (centres[:, 1] < 0).any() else 1  # à cheval sur le plan de symétrie
            tri, centres = tri[centres[:, 1] > 0], centres[centres[:, 1] > 0]
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]) / 2  # normale x aire
        if nom.startswith("inlet_"):
            n *= np.sign(n[:, 0])[:, None]  # vers l'arrière, dans le conduit
        else:
            n *= np.where((n[:, 2] < 0) == (centres[:, 2].mean() > 0), 1, -1)[:, None]  # vers l'intérieur du fuselage
        sonde = pv.PolyData(centres).sample(fluide)
        valide = sonde["vtkValidPointMask"].astype(bool)
        debits[nom] = facteur * float((sonde["rho"] * np.einsum("ij,ij->i", sonde["U"], n))[valide].sum())
        if nom.startswith(("vent_", "bleed_")):
            total = (total or 0.0) + debits[nom] * (2 if demi_avion and facteur == 1 else 1)
    return debits, total
