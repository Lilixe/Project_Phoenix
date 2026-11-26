"""Efforts et moments écrits par OpenFOAM au fil des itérations (postProcessing/efforts/)."""

from pathlib import Path  # noms des fichiers

import numpy as np  # calcul numérique


def _versions(dossier, fichier):
    """force.dat, puis force_0.dat, force_1.dat... dans l'ordre d'écriture : quand le solveur redémarre au même
    point, OpenFOAM n'écrase pas le fichier existant, il en ouvre un nouveau à côté."""
    nom = Path(fichier)
    candidats = [dossier / fichier, *dossier.glob(f"{nom.stem}_*{nom.suffix}")]
    return sorted((f for f in candidats if f.exists()), key=lambda f: f.stat().st_mtime)


def _lire_series(case, mesure, fichiers, depuis, jusqu_a=None):
    """Tableaux de postProcessing/<mesure>/ de l'itération `depuis` à `jusqu_a`, un par fichier, une ligne par itération.

    OpenFOAM ouvre un nouveau dossier à chaque redémarrage du solveur, nommé d'après l'itération de départ ;
    ils sont mis bout à bout. Si une itération a été recalculée, c'est la dernière version qui est gardée.
    `jusqu_a` (dernière itération sauvegardée) écarte les itérations d'un calcul interrompu dont les champs sont perdus.
    """
    dossiers = sorted((d for d in (case / "postProcessing" / mesure).iterdir() if float(d.name) >= depuis),
                      key=lambda d: float(d.name))
    tableaux = [np.vstack([t for d in dossiers for f in _versions(d, fichier)
                           if (t := np.loadtxt(f, ndmin=2)).size]) for fichier in fichiers]
    _, derniers = np.unique(tableaux[0][::-1, 0], return_index=True)
    garder = len(tableaux[0]) - 1 - derniers  # dans l'ordre des itérations
    if jusqu_a is not None:
        garder = garder[tableaux[0][garder, 0] <= jusqu_a]
    return [tableau[garder] for tableau in tableaux]


def lire_efforts(case, depuis=0, jusqu_a=None):
    """Renvoie (itérations, forces, moments) de l'itération `depuis` à `jusqu_a`, dans le repère de la pièce."""
    forces, moments = _lire_series(case, "efforts", ["force.dat", "moment.dat"], depuis, jusqu_a)
    return forces[:, 0], forces[:, 1:4], moments[:, 1:4]


def lire_pression(case, mesure, depuis=0, jusqu_a=None):
    """Pression moyenne sur une face (Pa) à chaque itération de `depuis` à `jusqu_a`, écrite par une mesure surfaceFieldValue."""
    (valeurs,) = _lire_series(case, mesure, ["surfaceFieldValue.dat"], depuis, jusqu_a)
    return valeurs[:, 1]


def moyenne_et_derive(serie):
    """Moyenne des 200 dernières itérations, et son écart à la moyenne des 200 précédentes.

    La dérive dit si la valeur est stabilisée ; elle vaut nan tant qu'il n'y a pas 400 itérations.
    """
    moyenne = serie[-200:].mean()
    return moyenne, (moyenne - serie[-400:-200].mean() if len(serie) >= 400 else float("nan"))


def direction_vent(alpha, derapage=0):
    """Direction du vent amont dans le repère de la pièce (x vers l'arrière, y à droite, z vers le haut) :
    incidence alpha (vent montant), dérapage positif quand le vent vient de la droite (degrés)."""
    a, b = np.radians(alpha), np.radians(derapage)
    return np.array([np.cos(a) * np.cos(b), -np.sin(b), np.sin(a) * np.cos(b)])


def repere_vent(forces, alpha, derapage=0):
    """Traînée (dans l'axe du vent) et portance (perpendiculaire au vent, dans le plan de symétrie de la pièce)
    à partir des forces dans le repère de la pièce."""
    a = np.radians(alpha)
    return forces @ direction_vent(alpha, derapage), forces[:, 2] * np.cos(a) - forces[:, 0] * np.sin(a)
