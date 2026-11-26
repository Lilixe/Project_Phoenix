"""Tri des faces de paroi entre la peau extérieure et les parois internes (conduits, tube de poussée).

Une face est interne si l'air qui la touche est enfermé dans la pièce : on ne peut pas l'atteindre depuis
l'extérieur sans passer par un passage plus étroit que 2 x RAYON. Le tri se fait sur une grille de petits cubes :
  1. les cubes traversés par la paroi sont marqués ;
  2. l'air « du large » est celui qui est à plus de RAYON de toute paroi, et relié au bord de la grille ;
  3. cet air est regonflé jusqu'aux parois, sans les traverser ;
  4. une face est extérieure si l'air juste devant elle fait partie de cet air regonflé.
"""

import numpy as np            # calcul numérique
from scipy import ndimage     # opérations sur la grille

PAS = 0.005     # côté des cubes de la grille (m)
RAYON = 0.060   # plus grand que le rayon du plus gros conduit, le tube de poussée (54 mm)


def faces_internes(centres, normales, points_paroi):
    """Renvoie un tableau de booléens : vrai pour les faces internes.

    centres, normales : centre de chaque face et normale tournée vers la matière (hors du fluide)
    points_paroi      : points décrivant toute la paroi de la pièce entière, ouvertures du moteur comprises
    """
    marge = 2 * RAYON
    origine = points_paroi.min(axis=0) - marge
    taille = np.ceil((points_paroi.max(axis=0) + marge - origine) / PAS).astype(int)

    def cubes(points):
        return np.clip(((points - origine) / PAS).astype(int), 0, taille - 1)

    # 1. cubes de paroi, épaissis d'un cube pour qu'ils forment une cloison sans trou
    paroi = np.zeros(taille, dtype=bool)
    i = cubes(points_paroi)
    paroi[i[:, 0], i[:, 1], i[:, 2]] = True
    paroi = ndimage.binary_dilation(paroi, structure=np.ones((3, 3, 3), dtype=bool))

    # 2. air du large : à plus de RAYON de la paroi, et relié au coin de la grille
    distance = ndimage.distance_transform_edt(~paroi, sampling=PAS)
    zones, _ = ndimage.label(distance > RAYON)
    large = zones == zones[0, 0, 0]

    # 3. regonflé jusqu'aux parois : assez pour revenir dans les angles rentrants, sans traverser les cloisons
    proche_du_large = ndimage.distance_transform_edt(~large, sampling=PAS) < 1.45 * RAYON + 2 * PAS
    air_exterieur = ndimage.binary_propagation(large, mask=proche_du_large & ~paroi)

    # 4. l'air devant chaque face, côté fluide, sondé à quelques distances : près d'une arête ou d'un angle,
    #    le premier point tombe souvent dans un cube de paroi
    exterieure = np.zeros(len(centres), dtype=bool)
    for recul in (2.5, 4, 6, 9):
        devant = cubes(centres - recul * PAS * normales)
        exterieure |= air_exterieur[devant[:, 0], devant[:, 1], devant[:, 2]]
    return ~exterieure
