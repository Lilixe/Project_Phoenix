"""Paramètres du calcul CFD : tout ce qui se règle d'un calcul à l'autre est ici."""

import json     # valeurs d'essai transmises par campagne.py
import os       # variable d'environnement de campagne.py
import pathlib  # chemins des fichiers


# Géométrie (dossier geometrie/), repère de la CAO : x du nez vers la tuyère, y à droite, z vers le haut
MM = 1e-3  # la CAO est en millimètres, le calcul en mètres
# Peau avec conduits internes, en régions : corps (parois), engine_face, jet_inlet et, en option, secondary_air
# (arrivée d'air à pression ambiante au fond du tube de poussée).
#   jet_revD_CFD_regions_ecope_B.stl         écope B : carénages d'entrée d'air modifiés, air secondaire par un anneau
#   jet_revD_CFD_ouies_<version>/             géométries à ouïes (V5, V1E, V1H) : l'air passe par le compartiment moteur
stl_cfd = pathlib.Path("geometrie") / "jet_revD_CFD_regions_ecope_B.stl"
demi_avion = True  # ne calculer que le côté y > 0 : deux fois plus rapide, valable sans dérapage
# Boîte maillée finement (niveau 8 : L/1024, environ 2 mm) pour que les passages étroits (grilles, prélèvements d'air,
# compartiment moteur) ne soient pas bouchés par le maillage : [[xmin, ymin, zmin], [xmax, ymax, zmax]] en mm, ou None
zone_fine = None
# Maillage fin : maille de surface L/1024 sur toute la pièce au lieu de L/512, transitions entre niveaux plus courtes
# (2 mailles au lieu de 3) : environ 2,5 fois plus de mailles et de temps de calcul ; mémoire de WSL portée à 20 Go
# (%USERPROFILE%\.wslconfig). Sert à vérifier que l'écart entre deux géométries ne vient pas du maillage
maillage_fin = False

# Références des coefficients (budget de masse et aile de la révision D)
S_ref = 0.878       # surface alaire de référence (m²)
corde_ref = 0.7196  # corde aérodynamique moyenne, MAC (m)
envergure_ref = 1.400  # envergure (m) : référence des coefficients de roulis et de lacet
x_ba_mac = 1.0934   # position du bord d'attaque de la MAC depuis le nez (m) ; 1.043 avant le 2026-11-09
x_cg = 1.2589       # position du centre de gravité depuis le nez, réservoirs pleins (m) ; 1.1915 avant le 2026-11-09
z_cg = 0.0          # hauteur du centre de gravité : supposé sur l'axe de la turbine (m)

# Moteur à pleine puissance (JetCat P100-RX) ; sources dans geometrie/CL_ecoulement_interne_revD.md
debit_air = 0.23      # débit d'air aspiré à la face compresseur (kg/s)
debit_jet = 0.2352    # débit du jet, carburant compris (kg/s)
vitesse_jet = 434.7   # vitesse du jet (m/s) : sert à passer de la température totale à la température statique
T_jet = 725           # température des gaz en sortie de turbine, EGT (°C) : 720-730 °C à pleine puissance
cp_gaz = 1150         # capacité thermique massique des gaz brûlés (J/kg/K)
# Air secondaire (géométries avec secondary_air) : None, l'air entre librement à pression ambiante, aspiré par le jet ;
# sinon débit imposé pour l'avion entier (kg/s)
debit_secondaire = 0.2

# Air et écoulement
rho = 1.225   # masse volumique (kg/m³)
p_amb = 101325  # pression ambiante (Pa) ; avec rho, elle fixe la température ambiante (288 K)
mu = 1.8e-5   # viscosité dynamique à la température ambiante (Pa·s) ; elle croît avec la température (Sutherland)
U = 50.0      # vitesse amont (m/s)
incidences = [2]  # balayage complet : [0, 2, 4, 6, 8, 10] ; incidences calculées l'une après l'autre (degrés)
# Dérapage β (degrés), le même pour toutes les incidences : positif, le vent vient de la droite. Le demi-avion
# l'interdit (plan de symétrie) : mettre demi_avion = False
derapage = 0
y_plus = 60   # y+ visé : au milieu de la plage 30-100 des lois de paroi

# Calcul OpenFOAM, lancé dans WSL (Ubuntu)
case = pathlib.Path("cas_openfoam")  # réglages OpenFOAM (system/, constant/, 0/) et champs bruts
WSL = "Ubuntu-24.04"
OPENFOAM = "/usr/lib/openfoam/openfoam2606/etc/bashrc"
N_PROC = 8  # nombre de processus du calcul parallèle (cœurs physiques)

# Convergence : chaque incidence avance par blocs et s'arrête dès que les efforts sont stabilisés : traînée, efforts de
# pression sur les faces du moteur (ils entrent dans l'effort net) et, si portance_suivie, portance
bloc = 250              # itérations entre deux contrôles (et deux sauvegardes des champs)
iterations_min = 500    # itérations minimales par incidence
iterations_max = 3500   # plafond par incidence, si la stabilisation n'est pas atteinte (2000 avant la rev H)
tolerance = 0.5         # écart admis entre la moyenne des 200 dernières itérations et celle des 200 précédentes (N, avion entier)
portance_suivie = True  # False pour un essai de propulsion à incidence fixe : la portance oscille de ±1 N et retarde l'arrêt
iterations_pilote = 500  # plafond du calcul pilote (python main.py --pilote), qui s'arrête lui aussi à la stabilisation
iterations_rapide = 250  # balayage rapide (python main.py --rapide) : durée fixe par incidence, double pour la première

# Visualisation
N_LARGEUR = 41  # nombre de lignes de courant sur la largeur (réglable ensuite par le curseur de la fenêtre)

# Résultats du dernier calcul (un dossier par incidence, plus la polaire) et archives (une copie datée par calcul)
resultats = pathlib.Path("resultats")
archives = pathlib.Path("archives")
nom_archive = None  # ajouté à la date du dossier d'archive (par ex. "V1P_beta5"), ou None

# Essais automatiques (campagne.py) : les valeurs de l'essai en cours remplacent celles de ce fichier, le temps du calcul
if "RC_CFD_ESSAI" in os.environ:
    essai = json.loads(os.environ["RC_CFD_ESSAI"])
    if inconnus := set(essai) - set(globals()):
        raise KeyError(f"RC_CFD_ESSAI : paramètres inconnus {sorted(inconnus)}")
    globals().update({nom: pathlib.Path(valeur) if nom == "stl_cfd" else valeur for nom, valeur in essai.items()})
