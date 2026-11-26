"""Lecture d'un STL ASCII à plusieurs régions (une région par bloc « solid nom ... endsolid »)."""

import numpy as np  # calcul numérique


def lire_regions(chemin):
    """Renvoie {nom de la région: triangles}, les triangles étant un tableau (n, 3 sommets, 3 coordonnées)."""
    regions, nom, sommets = {}, None, []
    with open(chemin, encoding="ascii", errors="replace") as fichier:
        for ligne in fichier:
            mots = ligne.split()
            if not mots:
                continue
            if mots[0] == "solid":
                nom, sommets = mots[1], []
            elif mots[0] == "vertex":
                sommets.append([float(x) for x in mots[1:4]])
            elif mots[0] == "endsolid":
                regions[nom] = np.array(sommets).reshape(-1, 3, 3)
    return regions


def aire(triangles):
    """Aire totale d'un tableau de triangles."""
    return 0.5 * np.linalg.norm(np.cross(triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0]), axis=1).sum()
