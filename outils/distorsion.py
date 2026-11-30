"""Qualité de l'air à la face compresseur : giration et distorsion DC60, sur un champ ou sur les relevés successifs.

Les relevés viennent de la fonction face_compresseur de controlDict (écrite par main.py) : p, U et rho sur les faces
d'engine_face toutes les RELEVE itérations, dans postProcessing/face_compresseur/<itération>/<champ>_engine_face.raw.
L'écoulement de l'entrée d'air peut osciller d'une itération à l'autre (104 m/s, Phoenix : ±200 Pa sur la pression de
face) ; un DC60 pris sur le seul dernier champ n'est alors qu'un instantané.
"""

import pathlib  # dossiers des relevés

import numpy as np                  # calcul numérique
from scipy.spatial import cKDTree   # appariement des faces des relevés avec celles du maillage lu

RELEVE = 10  # itérations entre deux relevés de la face compresseur


def qualite_face(centres, aires, normales, u, pt, rho_moyen, demi_avion):
    """Giration (°, par face) et DC60 de la face compresseur, complétée par symétrie en demi-avion.

    DC60 : écart entre la pression totale moyenne et celle du secteur de 60° le plus pauvre, rapporté à la pression
    dynamique moyenne de la face (vitesse axiale moyenne). Renvoie un dictionnaire ; les tableaux par face (centres,
    aires, pt, giration) sont ceux de la face entière.
    """
    axe = np.average(normales, axis=0, weights=aires)
    axe /= np.linalg.norm(axe)
    if demi_avion:
        miroir = np.array([1, -1, 1])
        centres, u = np.vstack([centres, centres * miroir]), np.vstack([u, u * miroir])
        aires, pt = np.tile(aires, 2), np.tile(pt, 2)
    if np.sum(u @ axe * aires) < 0:
        axe = -axe  # axe orienté dans le sens de l'écoulement, vers le moteur
    centre = np.average(centres, axis=0, weights=aires)
    rayons = centres - centre
    rayons -= np.outer(rayons @ axe, axe)  # dans le plan de la face
    e1 = rayons[np.argmax(np.linalg.norm(rayons, axis=1))]
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(axe, e1)
    angle_position = np.degrees(np.arctan2(rayons @ e2, rayons @ e1)) % 360
    u_axial = u @ axe
    u_tangentiel = np.einsum("ij,ij->i", u, np.cross(axe, rayons)) / np.maximum(np.linalg.norm(rayons, axis=1), 1e-9)
    q_face = 0.5 * rho_moyen * (np.sum(u_axial * aires) / aires.sum()) ** 2  # pression dynamique moyenne (Pa)
    pt_moyenne = np.average(pt, weights=aires)
    pt_secteurs = [  # secteurs de 60° tous les 5°
        np.average(pt[dans], weights=aires[dans])
        for debut in range(0, 360, 5)
        if (dans := (angle_position - debut) % 360 < 60).any()
    ]
    return dict(
        centres=centres, aires=aires, pt=pt, centre=centre,
        giration=np.degrees(np.arctan2(u_tangentiel, u_axial)),  # positif : rotation directe autour de l'axe
        q_face=q_face, pt_moyenne=pt_moyenne, pt_min_secteur=min(pt_secteurs),
        DC60=(pt_moyenne - min(pt_secteurs)) / q_face,
    )


def _lire_raw(fichier):
    """Coordonnées et valeurs d'un fichier raw d'OpenFOAM (lignes « x y z valeur(s) »)."""
    donnees = np.loadtxt(fichier, comments="#", ndmin=2)
    return donnees[:, :3], donnees[:, 3:]


def distorsion_releves(case, debut, fin, face, p_amb, demi_avion):
    """DC60 sur les relevés de la face compresseur pris entre les itérations debut (exclue) et fin (incluse).

    face : patch engine_face lu par pyvista, avec ses aires (« Area ») et ses normales (« Normals ») ; les relevés sont
    appariés à ses faces par leurs centres. Renvoie None s'il y a moins de 5 relevés, sinon un dictionnaire :
    DC60 du champ moyen (p, U, rho moyennés), puis moyenne, écart-type, minimum et maximum des DC60 instantanés.
    """
    dossier = pathlib.Path(case) / "postProcessing" / "face_compresseur"
    iterations = sorted(int(d.name) for d in dossier.glob("*") if d.name.isdigit() and debut < int(d.name) <= fin) \
        if dossier.exists() else []
    centres_face = face.cell_centers().points
    arbre = cKDTree(centres_face)
    champs, instantanes = [], []
    for it in iterations:
        try:
            xyz, p = _lire_raw(dossier / str(it) / "p_engine_face.raw")
            _, u = _lire_raw(dossier / str(it) / "U_engine_face.raw")
            _, rho = _lire_raw(dossier / str(it) / "rho_engine_face.raw")
        except (OSError, ValueError):
            continue  # relevé incomplet (calcul interrompu pendant l'écriture)
        ecart, ordre = arbre.query(xyz)
        # centres d'OpenFOAM (barycentres pondérés) et de pyvista (moyenne des sommets) : écart bien inférieur à
        # la taille d'une face (1,6 mm)
        if len(ordre) != len(centres_face) or ecart.max() > 5e-4 or len(set(ordre)) != len(ordre):
            continue  # faces non appariées : maillage différent
        p_f, u_f, rho_f = np.empty(len(ordre)), np.empty((len(ordre), 3)), np.empty(len(ordre))
        p_f[ordre], u_f[ordre], rho_f[ordre] = p[:, 0], u, rho[:, 0]
        champs.append((p_f, u_f, rho_f))
    if len(champs) < 5:
        return None
    aires, normales = face["Area"], face["Normals"]

    def dc60(p_f, u_f, rho_f):
        pt = p_f - p_amb + 0.5 * rho_f * np.einsum("ij,ij->i", u_f, u_f)
        return qualite_face(centres_face, aires, normales, u_f, pt, rho_f.mean(), demi_avion)

    instantanes = [dc60(*c) for c in champs]
    moyen = dc60(*(np.mean([c[k] for c in champs], axis=0) for k in range(3)))
    valeurs = np.array([r["DC60"] for r in instantanes])
    return dict(
        n=len(champs), premiere=iterations[0], derniere=iterations[-1],
        DC60_champ_moyen=float(moyen["DC60"]), pt_moyenne=float(moyen["pt_moyenne"]),
        pt_min_secteur=float(moyen["pt_min_secteur"]), q_face=float(moyen["q_face"]),
        DC60_moyenne=float(valeurs.mean()), DC60_ecart_type=float(valeurs.std()),
        DC60_min=float(valeurs.min()), DC60_max=float(valeurs.max()),
    )
