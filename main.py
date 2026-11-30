"""Chaîne de calcul CFD : contrôle de la géométrie, maillage, solveur, post-traitement, archivage.

Organisation du projet :
    main.py             ce script : le calcul complet, de la CAO aux résultats archivés
    post_traitement.py  bilan chiffré, page web 3D et fenêtre interactive d'une incidence (relançable seul)
    parametres.py       tout ce qui se règle : géométrie, références, moteur, air, incidences, convergence
    geometrie/          fichiers exportés de la CAO (STEP, STL)
    resultats/          résultats du dernier calcul : un dossier par incidence, plus la polaire
    archives/           une copie datée des résultats par calcul
    cas_openfoam/       réglages OpenFOAM (system/, constant/, 0/) et champs bruts du dernier calcul
    outils/             fonctions communes : lecture du STL et des efforts, polaire, page web 3D

Lancement :
    python main.py            calcul complet ; après une interruption, reprend là où il s'est arrêté
    python main.py --pilote   calcul court sur la première incidence, arrêté à la stabilisation des efforts
    python main.py --rapide   toutes les incidences à durée courte et fixe, pour un premier aperçu des valeurs
    python main.py --neuf     refait tout, maillage compris
"""

import ctypes      # empêcher la mise en veille de Windows pendant le calcul
import datetime    # date du dossier d'archive
import json        # paramètres transmis au post-traitement
import shutil      # copie des résultats vers l'archive
import subprocess  # lancer OpenFOAM (mailleur et solveur)
import sys         # interpréteur Python courant

import numpy as np    # calcul numérique
import trimesh        # contrôle de la peau (étanchéité, volume, boîte englobante)

from outils.distorsion import RELEVE  # itérations entre deux relevés de la face compresseur
from outils.efforts import (  # efforts au fil des itérations
    direction_vent, lire_efforts, lire_pression, moyenne_et_derive, repere_vent,
)
from outils.polaire import ecrire_polaire  # tableau et courbes de la polaire
from outils.stl import aire, lire_regions  # lecture du STL à plusieurs régions
from parametres import (
    MM, N_PROC, OPENFOAM, WSL, S_ref, T_jet, U, archives, bloc, case, corde_ref, cp_gaz, debit_air, debit_jet,
    debit_secondaire, demi_avion, derapage, envergure_ref, incidences, iterations_max, iterations_min, iterations_pilote,
    iterations_rapide, maillage_fin, mu, nom_archive, p_amb, portance_suivie, resultats, rho, stl_cfd, tolerance,
    vitesse_jet, x_ba_mac, x_cg, y_plus, z_cg, zone_fine,
)

if derapage and demi_avion:
    raise RuntimeError("Dérapage : le demi-avion suppose un écoulement symétrique, mettre demi_avion = False")


# Le PC ne doit pas se mettre en veille pendant le calcul (réglage levé à la fin du script)
ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)


# ---------------------------------------------------------------------------
# 1. Géométrie
# ---------------------------------------------------------------------------

# Peau de la pièce avec ses conduits internes, en régions : corps (parois), engine_face (face compresseur,
# où l'air est aspiré), jet_inlet (entrée du jet dans le tube de poussée) et, selon le fichier,
# secondary_air (arrivée d'air à pression ambiante au fond du tube de poussée)
regions = {nom: triangles * MM for nom, triangles in lire_regions(stl_cfd).items()}
ouvertures = [nom for nom in regions if nom != "corps"]
if not {"corps", "engine_face", "jet_inlet"} <= set(regions) <= {"corps", "engine_face", "jet_inlet", "secondary_air"}:
    raise RuntimeError(f"{stl_cfd} : régions {sorted(regions)} inattendues")
if debit_secondaire is not None and "secondary_air" not in regions:
    raise RuntimeError(f"{stl_cfd} n'a pas d'arrivée d'air secondaire : mettre debit_secondaire = None")

sommets = np.vstack(list(regions.values())).reshape(-1, 3)
peau = trimesh.Trimesh(vertices=sommets, faces=np.arange(len(sommets)).reshape(-1, 3))
peau.merge_vertices()
if not peau.is_watertight:
    raise RuntimeError(f"{stl_cfd} n'est pas étanche : la peau doit être une surface fermée.")

bornes = peau.bounds             # boîte englobante (m)
L = bornes[1, 0] - bornes[0, 0]  # longueur caractéristique (m) : longueur de la pièce selon x
aire_face = aire(regions["engine_face"])  # m²
aire_jet = aire(regions["jet_inlet"])     # m²
aires_ouvertures = {nom: aire(regions[nom]) for nom in ouvertures}  # m²
print(f"Pièce : L = {L:.3f} m, volume = {peau.volume:.4f} m³, {len(peau.faces)} triangles")
print(f"Face compresseur : {aire_face * 1e6:.0f} mm², entrée du jet : {aire_jet * 1e6:.0f} mm²")

# snappyHexMesh lit le fichier tel quel et le convertit en mètres (scale dans snappyHexMeshDict)
stl = case / "constant" / "triSurface" / "jet.stl"
stl.parent.mkdir(parents=True, exist_ok=True)
shutil.copy(stl_cfd, stl)


# ---------------------------------------------------------------------------
# 2. Moteur
# ---------------------------------------------------------------------------

# Le solveur est compressible (rhoSimpleFoam) : le jet entre chaud et peu dense, à son vrai débit. Sa température
# et sa masse volumique agissent sur son mélange avec l'air du tube de poussée, sur l'air secondaire qu'il entraîne
# et sur le panache. Les gaz brûlés y sont traités comme de l'air (même R, même cp) ; seul le passage de la
# température totale (EGT) à la température statique utilise le cp des gaz brûlés.
R_AIR = 287.05                                                   # constante de l'air (J/kg/K)
T_amb = p_amb / (R_AIR * rho)                                    # température ambiante (K)
T_jet_statique = T_jet + 273.15 - vitesse_jet**2 / (2 * cp_gaz)  # température statique du jet (K)
rho_jet = p_amb / (R_AIR * T_jet_statique)                       # masse volumique du jet, à pression ambiante (kg/m³)
vitesse_jet_calcul = debit_jet / (rho_jet * aire_jet)            # vitesse que donne le débit sur la section du STL (m/s)
mach_jet = vitesse_jet_calcul / np.sqrt(1.4 * R_AIR * T_jet_statique)
poussee = debit_jet * vitesse_jet_calcul                         # poussée brute du jet (N)

# Le jet entre en pression et température totales imposées, et non plus à débit imposé : à débit imposé, la pression
# de la colonne de gaz du tube de poussée n'était ancrée nulle part et battait d'une borne pMin/pMax à l'autre
# (campagne Phoenix, tuyère directe). La température totale est celle du solveur (cp de constant/thermophysicalProperties),
# qui redonne la température statique du jet à sa vitesse ; la pression totale est celle qui fait passer debit_jet
# pour la pression statique trouvée sur la face, recalée après chaque bloc d'itérations (caler_jet).
CP_SOLVEUR = 1005.0                                              # J/kg/K, comme constant/thermophysicalProperties
GAMMA_SOLVEUR = CP_SOLVEUR / (CP_SOLVEUR - R_AIR)
T0_jet = T_jet_statique + vitesse_jet_calcul**2 / (2 * CP_SOLVEUR)  # température totale du jet dans le solveur (K)


def pression_totale_jet(p_statique):
    """Pression totale (Pa) qui fait passer debit_jet sur jet_inlet à T0_jet, sous la pression statique donnée."""
    T = T_jet_statique
    for _ in range(30):  # point fixe : masse volumique, vitesse et température statique
        vitesse = debit_jet / (p_statique / (R_AIR * T) * aire_jet)
        T = T0_jet - vitesse**2 / (2 * CP_SOLVEUR)
    mach2 = vitesse**2 / (GAMMA_SOLVEUR * R_AIR * T)
    return p_statique * (1 + (GAMMA_SOLVEUR - 1) / 2 * mach2) ** (GAMMA_SOLVEUR / (GAMMA_SOLVEUR - 1))


p0_jet = pression_totale_jet(p_amb)  # premier essai, avant que le calcul ne donne la pression sur la face

print(f"Moteur : {debit_air} kg/s aspirés, soit {debit_air / (rho * aire_face):.1f} m/s à la face compresseur")
print(f"Jet : {debit_jet} kg/s, {T_jet} °C en sortie de turbine, {T_jet_statique - 273.15:.0f} °C statique, "
      f"{rho_jet:.3f} kg/m³ : {vitesse_jet_calcul:.1f} m/s, Mach {mach_jet:.2f} (poussée {poussee:.0f} N)")
if abs(vitesse_jet_calcul / vitesse_jet - 1) > 0.03:
    print(f"  Attention : la section de jet_inlet du STL donne {vitesse_jet_calcul:.0f} m/s au lieu de {vitesse_jet} m/s")


# ---------------------------------------------------------------------------
# 3. Hauteur de première cellule (couche limite)
# ---------------------------------------------------------------------------

Re = rho * U * L / mu             # nombre de Reynolds
Cf = 0.026 * Re ** (-1 / 7)       # coefficient de frottement (plaque plane turbulente)
tau = 0.5 * Cf * rho * U**2       # contrainte pariétale (Pa)
u_t = np.sqrt(tau / rho)          # vitesse de frottement (m/s)
y1 = y_plus * mu / (rho * u_t)    # distance à la paroi du centre de la première cellule (m)

# Couches limites du maillage : la dernière couche fait la moitié de la maille de surface,
# chaque couche est 1,3 fois plus fine que la suivante jusqu'à une première cellule de hauteur 2 y1.
niveau_surface = 8 if maillage_fin else 7  # niveau de la maille de surface dans snappyHexMeshDict (maille de fond L/4)
h_surface = L / 2 ** (niveau_surface + 2)  # maille de surface (m) : L/512, ou L/1024 en maillage fin
raison = 1.3
n_couches = max(1, 1 + int(np.log(0.5 * h_surface / (2 * y1)) / np.log(raison)))
h1 = 0.5 * h_surface / raison ** (n_couches - 1)

print(f"Re={Re:.2e}, y1={y1 * 1e3:.3f} mm : {n_couches} couches, première cellule de {h1 * 1e3:.2f} mm")


# ---------------------------------------------------------------------------
# 4. Maillage
# ---------------------------------------------------------------------------

def foam(commande, journal=None):
    """Lance une commande OpenFOAM dans WSL, depuis le dossier du cas ; la sortie va dans log.<journal>."""
    journal = journal or commande.split()[0]
    print(f"OpenFOAM : {commande if len(commande) < 100 else commande[:97] + '...'}  (cas_openfoam/log.{journal})")
    commande = f"source {OPENFOAM} && {{ {commande}; }} > log.{journal} 2>&1"
    # sortie déjà dans le journal : pas de fenêtre wsl, même lancé sans console (bot Discord, pythonw)
    subprocess.run(["wsl", "-d", WSL, "bash", "-c", commande], cwd=case, check=True,
                   creationflags=subprocess.CREATE_NO_WINDOW)


def vecteur(v):
    return "(" + " ".join(f"{x:.6g}" for x in v) + ")"


def ecrire_calcul(vent, iterations):
    """Écrit system/calcul : les valeurs que lisent les fichiers OpenFOAM de 0/, constant/ et system/."""
    k = 1.5 * (0.01 * U) ** 2                       # énergie turbulente amont : intensité de 1 %
    k_jet = 1.5 * (0.05 * vitesse_jet_calcul) ** 2  # énergie turbulente du jet : intensité de 5 %
    (case / "system" / "calcul").write_text(
        f"Uinf {vecteur(vent)};\n"
        f"kInf {k:.6g};\n"
        f"omegaInf {k / (10 * mu / rho):.6g};\n"  # rapport de viscosité amont nut/nu = 10
        f"rhoAir {rho:.6g};\n"
        f"pAmb {p_amb:.6g};\n"
        # bornes de la pression, de la température et de la vitesse pendant la convergence
        f"pMin {0.8 * p_amb:.6g};\npMax {1.2 * p_amb:.6g};\n"
        f"TMin {0.8 * T_amb:.6g};\nTMax {1.1 * (T_jet + 273.15):.6g};\n"
        f"UMax {1.5 * vitesse_jet_calcul:.6g};\n"
        f"TAmb {T_amb:.6g};\n"
        # viscosité de Sutherland, mu = As T^1,5 / (T + Ts), égale à mu à la température ambiante
        f"sutherlandAs {mu * (T_amb + 110.4) / T_amb**1.5:.6g};\n"
        "sutherlandTs 110.4;\n"
        # moteur : débits massiques aspiré et éjecté dans le domaine calculé, température statique du jet
        # (turbulence du jet : intensité 5 %, échelle 7 % du diamètre)
        f"debitAspire {cote * debit_air:.6g};\n"
        f"debitJet {cote * debit_jet:.6g};\n"
        f"rhoJet {rho_jet:.6g};\n"
        f"TJet {T_jet_statique:.6g};\n"
        f"T0Jet {T0_jet:.6g};\n"
        f"p0Jet {p0_jet:.6g};\n"
        f"gammaJet {GAMMA_SOLVEUR:.6g};\n"
        f"kJet {k_jet:.6g};\n"
        f"omegaJet {np.sqrt(k_jet) / (0.09**0.25 * 0.07 * np.sqrt(4 * aire_jet / np.pi)):.6g};\n"
        f"iterations {iterations};\n"
        f"bloc {bloc};\n"
        f"nProcessus {N_PROC};\n",
        newline="\n",
    )
    # Arrivée d'air secondaire, incluse par 0/U et 0/p : air libre à pression ambiante, ou débit imposé
    if debit_secondaire is None:
        u_secondaire = "type pressureInletOutletVelocity;\nvalue uniform (0 0 0);\n"
        p_secondaire = "type totalPressure;\np0 uniform $pAmb;\nvalue uniform $pAmb;\n"
    else:
        u_secondaire = (f"type flowRateInletVelocity;\nmassFlowRate {cote * debit_secondaire:.6g};\n"
                        f"rhoInlet {rho:.6g};\nvalue uniform (0 0 0);\n")
        p_secondaire = "type zeroGradient;\n"
    (case / "system" / "airSecondaire.U").write_text(u_secondaire, newline="\n")
    (case / "system" / "airSecondaire.p").write_text(p_secondaire, newline="\n")
    # Pression moyenne sur chaque face du moteur à chaque itération (postProcessing/pression_<face>/), incluse dans les
    # fonctions de controlDict ; sert au contrôle de stabilisation. Vide pendant le maillage, quand ces faces n'existent pas.
    (case / "system" / "mesuresOuvertures").write_text("".join(
        f"pression_{nom} {{ type surfaceFieldValue; libs (fieldFunctionObjects); regionType patch; name {nom}; "
        "operation areaAverage; fields (p); writeFields false; log false; writeControl timeStep; writeInterval 1; }\n"
        for nom in ouvertures) + (
        # débit massique du jet (phi est un flux de masse dans rhoSimpleFoam ; négatif, il entre), pour caler_jet
        "debit_jet_inlet { type surfaceFieldValue; libs (fieldFunctionObjects); regionType patch; name jet_inlet; "
        "operation sum; fields (phi); writeFields false; log false; writeControl timeStep; writeInterval 1; }\n"
        # champs de la face compresseur toutes les RELEVE itérations, pour un DC60 moyenné (outils/distorsion.py)
        + ("face_compresseur { type surfaces; libs (sampling); surfaceFormat raw; fields (p U rho); "
           f"writeControl timeStep; writeInterval {RELEVE}; "
           "surfaces { engine_face { type patch; patches (engine_face); interpolate false; } } }\n"
           if "engine_face" in ouvertures else "")
        ) if iterations > 0 else "", newline="\n")


# Avancement du calcul, pour reprendre après une interruption sans tout refaire :
# le maillage est gardé tant que la géométrie et ses réglages n'ont pas changé,
# les incidences déjà calculées sont gardées tant que l'écoulement et le moteur n'ont pas changé.
# Pour tout refaire : python main.py --neuf
fichier_avancement = case / "avancement.json"
avancement = {"maillage": None, "calcul": None, "faites": [], "en_cours": None}
if fichier_avancement.exists() and "--neuf" not in sys.argv:
    avancement = json.loads(fichier_avancement.read_text())


def noter_avancement(**valeurs):
    avancement.update(valeurs)
    fichier_avancement.write_text(json.dumps(avancement))


signature_maillage = {
    "geometrie": [stl_cfd.name, stl_cfd.stat().st_size, int(stl_cfd.stat().st_mtime)],
    "reglages": int((case / "system" / "snappyHexMeshDict").stat().st_mtime),
    "couches": [n_couches, raison], "demi_avion": demi_avion, "zone_fine": zone_fine, "niveau_surface": niveau_surface,
}
rapide = "--rapide" in sys.argv  # balayage à durée fixe et courte, pour un premier aperçu des valeurs
signature_calcul = {"U": U, "derapage": derapage, "rho": rho, "mu": mu, "p_amb": p_amb, "rapide": rapide,
                    "air_secondaire": debit_secondaire,
                    "moteur": [debit_air, debit_jet, vitesse_jet, T_jet, cp_gaz], "solveur": "rhoSimpleFoam",
                    "jet": "débit puis pression totale"}  # avant le 2026-11-06 : débit imposé

cote = 0.5 if demi_avion else 1.0  # part de la pièce présente dans le domaine calculé

if avancement["maillage"] == signature_maillage:
    print("Maillage existant réutilisé")
else:
    # Dimensions lues par blockMeshDict et snappyHexMeshDict.
    # Nez de la pièce en x = 0, pièce alignée sur +x : 5 L en amont, 15 L en aval, 5 L sur les côtés.
    (case / "system" / "geometrie").write_text(
        f"xmin {-5 * L:.6g};\nxmax {15 * L:.6g};\n"
        f"ymin {0 if demi_avion else -5 * L:.6g};\nymax {5 * L:.6g};\n"  # demi-avion : plan de symétrie en y = 0
        f"zmin {-5 * L:.6g};\nzmax {5 * L:.6g};\n"
        # zones raffinées : sillage lointain, puis voisinage de la pièce et sillage proche, puis paroi
        f"sillageMin {vecteur(bornes[0] - 0.25 * L)};\n"
        f"sillageMax {vecteur(bornes[1] + [L, 0.25 * L, 0.25 * L])};\n"
        f"procheMin {vecteur(bornes[0] - 0.1 * L)};\n"
        f"procheMax {vecteur(bornes[1] + [0.5 * L, 0.1 * L, 0.1 * L])};\n"
        f"distanceFine {0.01 * L:.6g};\n"
        # un point dans le fluide, en amont de la pièce
        f"pointFluide {vecteur([bornes[0, 0] - 2.03 * L, 0.013 * L, 0.017 * L])};\n"
        # couches limites sur la pièce
        f"nCouches {n_couches};\nraisonCouches {raison};\n",
        newline="\n",
    )
    ecrire_calcul(vent=[U, 0, 0], iterations=0)  # controlDict en a besoin dès le maillage

    # Ouvertures du moteur présentes dans le fichier de géométrie, lues par snappyHexMeshDict
    (case / "system" / "regionsNoms").write_text(
        "".join(f"{nom} {{ name {nom}; }}\n" for nom in ouvertures), newline="\n")
    (case / "system" / "regionsNiveaux").write_text("".join(
        f"{nom} {{ level ({niveau_surface} {niveau_surface}); patchInfo {{ type patch; }} }}\n" for nom in ouvertures),
        newline="\n")
    # Niveaux de la maille de surface de la pièce : (7 8), ou (8 8) en maillage fin
    (case / "system" / "niveauSurface").write_text(f"level ({niveau_surface} 8);\n", newline="\n")
    # Transition plus courte entre deux niveaux en maillage fin, pour limiter le nombre de mailles
    (case / "system" / "transitionNiveaux").write_text(f"nCellsBetweenLevels {2 if maillage_fin else 3};\n",
                                                       newline="\n")

    # Boîte maillée finement (zone_fine de parametres.py) ; fichiers vides si elle n'est pas réglée
    (case / "system" / "zoneFine").write_text(
        "" if zone_fine is None else
        f"zoneFine {{ type box; min {vecteur(np.array(zone_fine[0]) * MM)}; max {vecteur(np.array(zone_fine[1]) * MM)}; }}\n",
        newline="\n")
    (case / "system" / "zoneFineNiveau").write_text(
        "" if zone_fine is None else "zoneFine { mode inside; levels ((1e15 8)); }\n", newline="\n")

    # Champs du calcul précédent : à effacer avant de mailler, sinon snappyHexMesh écrit son maillage
    # dans le dernier dossier de résultats au lieu de constant/
    noter_avancement(maillage=None, calcul=None, faites=[], en_cours=None)
    foam("rm -rf processor* postProcessing && foamListTimes -rm", journal="nettoyage")
    foam(f"blockMesh -dict system/blockMeshDict.{'demi' if demi_avion else 'complet'}")  # boîte du domaine
    foam("snappyHexMesh -overwrite")   # raffinement, découpe autour de la pièce, couches limites (long)
    foam("checkMesh")
    noter_avancement(maillage=signature_maillage)


# ---------------------------------------------------------------------------
# 5. Solveur OpenFOAM et post-traitement
# ---------------------------------------------------------------------------

# Balayage en incidence : le maillage ne change pas, c'est le vent amont qui s'incline dans le plan (x, z).
# Chaque incidence repart de la solution de la précédente. Les réglages du solveur sont dans cas_openfoam/.
pilote = "--pilote" in sys.argv  # calcul court sur la première incidence, pour contrôler maillage, y+ et stabilité ;
# il s'arrête lui aussi à la stabilisation, au plus tard après iterations_pilote

if avancement["calcul"] != signature_calcul:
    foam("rm -rf processor* postProcessing && foamListTimes -rm", journal="nettoyage")
    shutil.rmtree(resultats, ignore_errors=True)  # résultats du calcul précédent (déjà archivés)
    noter_avancement(calcul=signature_calcul, faites=[], en_cours=None)


def derniere_iteration():
    """Dernière itération sauvegardée dans les champs du calcul parallèle."""
    return max((d.name for d in (case / "processor0").iterdir() if d.name.isdigit()), key=int)


def stabilise(alpha, depart):
    """Vrai si les efforts ne bougent plus de plus de `tolerance` (N, avion entier) entre la moyenne des 200 dernières
    itérations et celle des 200 précédentes : traînée, effort de pression sur chaque face du moteur et, si
    portance_suivie, portance. Affiche les dérives."""
    fin = int(derniere_iteration())  # au-delà, itérations d'un calcul interrompu, refaites à la reprise
    forces = lire_efforts(case, depart, fin)[1] / cote
    trainees, portances = repere_vent(forces, alpha, derapage)
    series = {"traînée": trainees, **({"portance": portances} if portance_suivie else {}),
              **({"force latérale": forces[:, 1]} if derapage else {})}
    for nom in ouvertures:  # effort de pression sur la face : écart à la pression ambiante x aire
        series[nom] = (lire_pression(case, f"pression_{nom}", depart, fin) - p_amb) * aires_ouvertures[nom]
    derives = {nom: moyenne_et_derive(serie)[1] for nom, serie in series.items()}
    if len(trainees) < 400:  # moyenne_et_derive en a besoin : historique des efforts incomplet
        print(f"  Historique des efforts incomplet : {len(trainees)} itérations lues entre {depart} et {fin}")
    print("  Dérives sur 200 itérations : " + ", ".join(f"{nom} {derive:+.2f} N" for nom, derive in derives.items()))
    return all(abs(derive) < tolerance for derive in derives.values())


def caler_jet():
    """Recale la pression totale du jet sur la pression statique moyenne de jet_inlet des 50 dernières itérations, pour
    que le débit reste debit_jet, et l'écrit dans les champs dont repart le bloc suivant. Sans historique : rien."""
    global p0_jet
    fin = int(derniere_iteration())
    try:
        p_face = lire_pression(case, "pression_jet_inlet", 0, fin)[-50:]
        debit = -lire_pression(case, "debit_jet_inlet", 0, fin)[-50:].mean() / cote
    except (FileNotFoundError, ValueError):
        return
    if len(p_face) < 50:
        return
    p0_jet = pression_totale_jet(p_face.mean())
    if "totalPressure" in (case / f"processor0/{fin}/p").read_text(errors="ignore").split("jet_inlet", 1)[-1][:200]:
        print(f"  Jet : {debit:.4f} kg/s pour {debit_jet} visés, pression statique {p_face.mean() - p_amb:+.0f} Pa, "
              f"pression totale recalée à {p0_jet:.0f} Pa")
        foam(" && ".join(f"foamDictionary processor{p}/{fin}/p -entry boundaryField.jet_inlet.p0 "
                         f"-set 'uniform {p0_jet:.6g}'" for p in range(N_PROC)), journal="jet")
        return
    # Premier recalage : le jet démarre en débit imposé (0/U), car la pression totale imposée à un écoulement au repos
    # s'emballe (pression statique de jet_inlet tombée à 0 en 95 itérations le 2026-11-06). On bascule ici, sur un
    # écoulement établi, comme dans l'essai à 21° qui a convergé en 29 itérations.
    print(f"  Jet : {debit:.4f} kg/s à débit imposé, pression statique {p_face.mean() - p_amb:+.0f} Pa ; "
          f"passage en pression totale {p0_jet:.0f} Pa, température totale {T0_jet:.0f} K")
    entrees = {
        "p": f"{{ type totalPressure; p0 uniform {p0_jet:.6g}; rho none; psi thermo:psi; gamma {GAMMA_SOLVEUR:.6g}; "
             f"value uniform {p_face.mean():.6g}; }}",
        "U": "{ type pressureInletVelocity; value uniform (0 0 0); }",
        "T": f"{{ type totalTemperature; T0 uniform {T0_jet:.6g}; gamma {GAMMA_SOLVEUR:.6g}; psi thermo:psi; "
             f"value uniform {T_jet_statique:.6g}; }}",
    }
    foam(" && ".join(f"foamDictionary processor{p}/{fin}/{champ} -entry boundaryField.jet_inlet -set '{entree}'"
                     for p in range(N_PROC) for champ, entree in entrees.items()), journal="jet")


for alpha in incidences[:1] if pilote else incidences:
    if alpha in avancement["faites"]:
        print(f"Incidence {alpha}° déjà calculée")
        continue
    vent = U * direction_vent(alpha, derapage)

    if not (case / "processor0").exists():
        ecrire_calcul(vent, 0)
        foam("decomposePar")
    if not (avancement["en_cours"] and avancement["en_cours"]["alpha"] == alpha):  # sinon : reprise de cette incidence
        noter_avancement(en_cours={"alpha": alpha, "depart": int(derniere_iteration())})
    depart = avancement["en_cours"]["depart"]

    # Vent de cette incidence, imposé aux frontières du domaine dans les champs dont on repart
    foam(" && ".join(
        f"foamDictionary processor{p}/{derniere_iteration()}/U -entry boundaryField.{frontiere}.freestreamValue"
        f" -set 'uniform {vecteur(vent)}'"
        for p in range(N_PROC) for frontiere in ("inlet", "outlet", "parois")
    ), journal="vent")

    # Le solveur avance par blocs jusqu'à stabilisation des efforts, ou jusqu'au plafond
    while True:
        faites = int(derniere_iteration()) - depart
        if rapide:
            if faites >= iterations_rapide * (2 if alpha == incidences[0] else 1):
                break
        else:
            plafond = iterations_pilote if pilote else iterations_max
            if faites >= plafond or (faites >= iterations_min and stabilise(alpha, depart)):
                print(f"Incidence {alpha}° : {'plafond atteint' if faites >= plafond else 'stabilisée'} "
                      f"après {faites} itérations")
                break
        caler_jet()
        ecrire_calcul(vent, depart + faites + bloc)
        foam(f"mpirun --allow-run-as-root -np {N_PROC} rhoSimpleFoam -parallel",  # stationnaire RANS compressible
             journal=f"rhoSimpleFoam_{alpha:04.1f}")

    foam("reconstructPar -latestTime")

    # Bilan et page web 3D de cette incidence (script séparé, relançable seul sans refaire le calcul)
    (case / "parametres.json").write_text(json.dumps({
        "geometrie": stl_cfd.name, "dossier_geometrie": stl_cfd.parent.as_posix(),
        "debit_secondaire": debit_secondaire, "debit_air": debit_air,
        "U": U, "alpha": alpha, "derapage": derapage, "rho": rho, "p_amb": p_amb, "mu": mu, "T_jet": T_jet, "demi_avion": demi_avion,
        "depart": depart, "S_ref": S_ref, "corde_ref": corde_ref, "envergure_ref": envergure_ref, "x_cg": x_cg, "z_cg": z_cg,
    }))
    subprocess.run([sys.executable, "post_traitement.py", "--sans-fenetre"], check=True)
    if not pilote:
        noter_avancement(faites=avancement["faites"] + [alpha], en_cours=None)

if pilote:
    print("Calcul pilote terminé : relancer sans --pilote pour le balayage complet, qui repart de ces champs")
    sys.exit()


# ---------------------------------------------------------------------------
# 6. Polaire et archivage
# ---------------------------------------------------------------------------

# Tableau et courbes de Cz, Cx, finesse et moment en fonction de l'incidence, foyer et marge statique
ecrire_polaire(resultats, x_ba_mac)

# Copie datée des résultats et des efforts : les calculs suivants ne l'effacent pas.
# Les champs bruts (plusieurs centaines de Mo) ne sont pas archivés.
archive = archives / (datetime.datetime.now().strftime("%Y-%m-%d_%Hh%M") + (f"_{nom_archive}" if nom_archive else ""))
shutil.copytree(resultats, archive)
shutil.copytree(case / "postProcessing" / "efforts", archive / "efforts")
print(f"Résultats archivés dans {archive}")


# ---------------------------------------------------------------------------
# 7. Fenêtre interactive
# ---------------------------------------------------------------------------

# Sur la dernière incidence calculée, la seule dont les champs bruts sont encore sur le disque
subprocess.run([sys.executable, "post_traitement.py"], check=True)
