"""Traînée interne par zone : conduits, plénums du compartiment moteur, turbine, tube de poussée.

Sert à vérifier les pressions de culot et de cloison. Les limites des zones sont celles de la famille de géométries
V1 à ouïes (compartiment moteur entre les cloisons x = 1328 et x = 1590, écran thermique Ø120 autour de la turbine).
"""

import numpy as np  # calcul numérique

# (nom, x min, x max) en mm, dans l'ordre ; les faces de la turbine sont triées avant, par leur rayon
ZONES = [("Conduits d'entrée (x < 1140)", -np.inf, 1140), ("Fusion en Y + manchon (1140-1328)", 1140, 1328),
         ("Plénum avant (1328-1475)", 1328, 1475), ("Plénum arrière (1475-1590)", 1475, 1590),
         ("Tube de poussée (x > 1590)", 1590, np.inf)]
TURBINE = "Turbine : écran Ø120 + tuyère"
R_TURBINE = 60.5  # mm : faces du compartiment à moins de ce rayon de l'axe (écran Ø120, tuyère)
SEUIL_TRANSVERSE = 0.7  # |n_x| au-delà duquel une face compte comme transversale (culot, cloison)


def tableau_zones(centres, normales, aires, efforts_pression, efforts_frottement, p, direction, axe):
    """Texte du tableau, une ligne par zone puis le détail par orientation des faces.

    centres (m), normales sortantes du fluide, aires (m²), efforts par face (N, avion entier), p : écart à la
    pression ambiante (Pa), direction : direction du vent (la traînée est comptée selon elle),
    axe : (y, z) de l'axe du moteur (m).
    """
    x = centres[:, 0] * 1e3
    r = np.hypot(centres[:, 1] - axe[0], centres[:, 2] - axe[1]) * 1e3
    trainee_p, trainee_f = efforts_pression @ direction, efforts_frottement @ direction
    # Turbine : paroi de l'écran et de la tuyère, plus le culot de tuyère (faces tournées vers l'arrière au-delà de
    # x = 1540) ; les faces transversales de l'écran (face avant, cadres) restent aux plénums qu'elles ferment
    longitudinale = np.abs(normales[:, 0]) <= SEUIL_TRANSVERSE
    culot_tuyere = (normales[:, 0] < -SEUIL_TRANSVERSE) & (x > 1540)
    turbine = (r <= R_TURBINE) & (x > 1328) & (x < 1590) & (longitudinale | culot_tuyere)
    groupes = [(nom, ~turbine & (x >= debut) & (x < fin)) for nom, debut, fin in ZONES]
    groupes.insert(3, (TURBINE, turbine))
    # Normale sortante du fluide, donc vers la matière : une face qui regarde vers l'arrière (culot) a n_x < 0
    orientations = [("faces tournées vers l'arrière (culots, cloisons avant)", normales[:, 0] < -SEUIL_TRANSVERSE),
                    ("faces tournées vers l'avant (cloisons arrière, cadres)", normales[:, 0] > SEUIL_TRANSVERSE),
                    ("parois longitudinales / obliques", np.abs(normales[:, 0]) <= SEUIL_TRANSVERSE)]
    lignes = []
    for nom, zone in groupes:
        if not zone.any():
            continue
        lignes.append(f"{nom:<36} {trainee_p[zone].sum() + trainee_f[zone].sum():+7.2f} N  (pression "
                      f"{trainee_p[zone].sum():+7.2f}, frottement {trainee_f[zone].sum():+5.2f}), p moyen "
                      f"{np.average(p[zone], weights=aires[zone]):+6.0f} Pa, aire {aires[zone].sum() * 1e4:5.0f} cm²")
        for libelle, sens in orientations:
            faces = zone & sens
            if not faces.any() or aires[faces].sum() * 1e6 < 50:  # moins de 50 mm² : sans intérêt
                continue
            lignes.append(f"     {libelle:<55} {trainee_p[faces].sum() + trainee_f[faces].sum():+6.2f} N, "
                          f"x {x[faces].min():.0f}-{x[faces].max():.0f}, r {r[faces].min():.0f}-{r[faces].max():.0f}, "
                          f"aire projetée {(aires[faces] * np.abs(normales[faces, 0])).sum() * 1e6:6.0f} mm², "
                          f"p moyen {np.average(p[faces], weights=aires[faces]):+6.0f} Pa")
    lignes.append(f"{'Total':<36} {trainee_p.sum() + trainee_f.sum():+7.2f} N")
    return "\n".join(lignes)
