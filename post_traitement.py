"""Post-traitement d'une incidence du calcul CFD : bilan chiffré, page web 3D, fenêtre interactive.

Lancé par main.py après chaque incidence ; se relance seul, sur la dernière incidence calculée :
    python post_traitement.py                  avec la fenêtre interactive
    python post_traitement.py --sans-fenetre   bilan et page web seulement
"""

import json  # paramètres du calcul écrits par main.py, bilan relu pour la polaire
import os    # calcul lancé en arrière-plan (bot Discord)
import sys   # options de la ligne de commande

import numpy as np    # calcul numérique
import pyvista as pv  # post-traitement 3D (champs de pression, vitesse, lignes de courant)

from outils.distorsion import distorsion_releves, qualite_face  # giration et DC60 de la face compresseur
from outils.efforts import (  # efforts au fil des itérations
    direction_vent, lire_efforts, lire_pression, moyenne_et_derive, repere_vent,
)
from outils.interieur import PAS, faces_internes  # tri entre peau extérieure et parois internes
from outils.ouvertures import debits_ouvertures  # débits par ouïe et par entrée d'air
from outils.page_web import ecrire_page_web  # page web 3D autonome
from outils.zones import tableau_zones  # traînée interne par zone
from parametres import N_LARGEUR, case, resultats


# Paramètres du calcul lu (ceux de parametres.py ont pu changer depuis)
calcul = json.loads((case / "parametres.json").read_text())
rho = calcul["rho"]              # masse volumique ambiante (kg/m³)
p_amb = calcul["p_amb"]          # pression ambiante (Pa) ; OpenFOAM donne la pression absolue
U = calcul["U"]                  # vitesse amont (m/s)
alpha = calcul["alpha"]          # incidence (degrés)
beta = calcul.get("derapage", 0)  # dérapage (degrés), positif : vent venant de la droite
S_ref = calcul["S_ref"]          # surface alaire de référence (m²)
corde_ref = calcul["corde_ref"]  # corde aérodynamique moyenne (m)
x_cg, z_cg = calcul["x_cg"], calcul["z_cg"]  # centre de gravité (m)
demi_avion = calcul["demi_avion"]            # seul le côté y > 0 a été calculé
entier = 2 if demi_avion else 1  # facteur pour passer du domaine calculé à l'avion entier


# ---------------------------------------------------------------------------
# 1. Lecture des résultats
# ---------------------------------------------------------------------------

lecteur = pv.POpenFOAMReader(str(case / "case.foam"))
lecteur.enable_all_patch_arrays()
lecteur.set_active_time_value(lecteur.time_values[-1])  # dernière itération
resultat = lecteur.read()
fluide = resultat["internalMesh"]
frontieres = resultat["boundary"]


def symetrique(maillage):
    """Complète un objet du demi-avion par son image dans le plan y = 0, pour l'affichage."""
    return maillage + maillage.reflect((0, 1, 0)) if demi_avion else maillage


q = 0.5 * rho * U**2  # pression dynamique amont (Pa)
for donnees in (fluide, *frontieres):
    for champs in (donnees.point_data, donnees.cell_data):
        champs["Cp"] = (champs["p"] - p_amb) / q  # coefficient de pression
        champs["vitesse"] = np.linalg.norm(champs["U"], axis=1)
        champs["temperature"] = champs["T"] - 273.15  # °C

peau = symetrique(frontieres["jet"])
bornes = np.array(peau.bounds).reshape(3, 2).T  # boîte englobante de la pièce (m)
L = bornes[1, 0] - bornes[0, 0]                  # longueur de la pièce selon x (m)
largeur = bornes[1, 1] - bornes[0, 1]
hauteur = bornes[1, 2] - bornes[0, 2]


# ---------------------------------------------------------------------------
# 2. Bilan chiffré
# ---------------------------------------------------------------------------

# Efforts et moments sur toutes les parois depuis le début de cette incidence, dans le repère de la pièce,
# avec les moments pris au nez. Moyenne sur les 200 dernières itérations ; la dérive par rapport aux
# 200 précédentes dit si c'est stabilisé.
_, forces, moments = lire_efforts(case, calcul["depart"], lecteur.time_values[-1])  # jusqu'aux champs lus
forces, moments = entier * forces, entier * moments
trainees, portances = repere_vent(forces, alpha, beta)
trainee_parois, derive_trainee = moyenne_et_derive(trainees)
portance_parois, derive_portance = moyenne_et_derive(portances)

# Parois internes (conduits d'admission, tube de poussée) : ce sont les faces de paroi dont l'air est enfermé
# dans la pièce. Leur effort vient de la pression et du frottement de la dernière itération.
paroi = frontieres["jet"].compute_cell_sizes(length=False, volume=False)
paroi = paroi.compute_normals(point_normals=False, auto_orient_normals=False, consistent_normals=False)
centres_paroi = paroi.cell_centers().points
ouvertures = [nom for nom in frontieres.keys() if nom in ("engine_face", "jet_inlet", "secondary_air")]

# Sortie du tube de poussée, au bout de la pièce sur l'axe du jet : bouchée pour le tri par un disque de points,
# sinon l'air du large remonterait de quelques centimètres dans le tube et ses parois passeraient pour de la peau
centre_jet = frontieres["jet_inlet"].cell_centers().points.mean(axis=0)
y_axe = 0.0 if demi_avion else centre_jet[1]
x_sortie = paroi.points[:, 0].max()
bord = paroi.points[paroi.points[:, 0] > x_sortie - 1e-3]
r_sortie = np.hypot(bord[:, 1] - y_axe, bord[:, 2] - centre_jet[2]).min()  # rayon intérieur de la lèvre de sortie
gy, gz = np.meshgrid(*2 * [np.arange(-r_sortie, r_sortie + PAS / 2, PAS / 2)])
dans_disque = np.hypot(gy, gz) <= r_sortie
bouchon = np.column_stack([np.full(dans_disque.sum(), x_sortie), y_axe + gy[dans_disque], centre_jet[2] + gz[dans_disque]])

points_paroi = np.vstack([centres_paroi, paroi.points, *(frontieres[nom].points for nom in ouvertures), bouchon])
if demi_avion:
    points_paroi = np.vstack([points_paroi, points_paroi * [1, -1, 1]])  # la pièce entière
interne = faces_internes(centres_paroi, paroi["Normals"], points_paroi)

efforts_pression = entier * paroi["Area"][:, None] * (paroi.cell_data["p"] - p_amb)[:, None] * paroi["Normals"]
efforts_frottement = -entier * paroi["Area"][:, None] * paroi.cell_data["wallShearStress"]
efforts_faces = efforts_pression + efforts_frottement  # pression sur la normale sortante, moins le frottement
effort_interne = efforts_faces[interne].sum(axis=0)

# Traînée interne par zone (conduits, plénums, turbine, tube de poussée), pour contrôler culots et cloisons
zones_internes = tableau_zones(centres_paroi[interne], paroi["Normals"][interne], entier * paroi["Area"][interne],
                               efforts_pression[interne], efforts_frottement[interne],
                               paroi.cell_data["p"][interne] - p_amb, direction_vent(alpha, beta),
                               (y_axe, centre_jet[2]))
moment_interne = (centres_paroi[interne, 2] * efforts_faces[interne, 0]
                  - centres_paroi[interne, 0] * efforts_faces[interne, 2]).sum()  # tangage, au nez
(trainee_interne,), (portance_interne,) = repere_vent(effort_interne[None, :], alpha, beta)

# Aérodynamique externe : toutes les parois moins les parois internes. C'est elle qui donne les coefficients.
trainee, portance = trainee_parois - trainee_interne, portance_parois - portance_interne
effort_normal = forces[-200:, 2].mean() - effort_interne[2]
moment_nez = moments[-200:, 1].mean() - moment_interne
moment = moment_nez + x_cg * effort_normal - z_cg * (forces[-200:, 0].mean() - effort_interne[0])  # au centre de gravité
Cx, Cz, Cm = trainee / (q * S_ref), portance / (q * S_ref), moment / (q * S_ref * corde_ref)

# Avion complet, parois internes comprises : seuls ces efforts comptent pour le vol. Avec des ouïes, la dépression
# du compartiment tire la peau vers l'intérieur et compense en partie la portance « externe » qu'elle crée autour
# des ouïes : le partage externe / interne de la portance et du moment n'a alors plus de sens physique.
moment_parois = moments[-200:, 1].mean() + x_cg * forces[-200:, 2].mean() - z_cg * forces[-200:, 0].mean()
Cz_parois, Cm_parois = portance_parois / (q * S_ref), moment_parois / (q * S_ref * corde_ref)

# Faces du moteur : la pression et la quantité de mouvement qui les traversent poussent aussi sur l'avion.
# engine_face avale de l'air (il sort du domaine), jet_inlet en éjecte (il y entre), et secondary_air,
# quand la géométrie en a une, laisse entrer de l'air à pression ambiante au fond du tube de poussée.
effort_moteur = np.zeros(3)
ecarts_pression = {}  # Pa : moyenne des 200 dernières itérations moins la dernière, par face
debit_secondaire = T_secondaire = p_secondaire = None  # kg/s, °C, Pa (écart à la pression ambiante)
for nom, sens in (("engine_face", 1), ("jet_inlet", -1), ("secondary_air", -1)):
    if nom not in ouvertures:
        continue
    face = frontieres[nom].compute_cell_sizes(length=False, volume=False).compute_normals(point_normals=False)
    aires, u, n, rho_face = face["Area"], face.cell_data["U"], face["Normals"], face.cell_data["rho"]
    if sens * np.sum(np.einsum("ij,ij->i", u, n) * aires) < 0:
        n = -n  # normales tournées vers l'extérieur du domaine
    debit = rho_face * np.einsum("ij,ij->i", u, n) * aires  # kg/s par cellule
    effort_moteur += entier * (((face.cell_data["p"] - p_amb) * aires)[:, None] * n + u * debit[:, None]).sum(axis=0)
    # La pression de la dernière itération peut s'écarter de beaucoup de sa moyenne (Phoenix : celle du jet bat d'une
    # borne pMin/pMax à l'autre) : le terme de pression est ramené, comme les efforts sur les parois, à la moyenne
    # des 200 dernières itérations de la pression moyenne de la face (mesure pression_<face> de main.py)
    try:
        historique = lire_pression(case, f"pression_{nom}", calcul["depart"], lecteur.time_values[-1])
    except (FileNotFoundError, ValueError):
        historique = np.empty(0)  # calcul sans cette mesure : pression de la dernière itération
    if len(historique) >= 200:
        ecart = historique[-200:].mean() - np.average(face.cell_data["p"], weights=aires)
        effort_moteur += entier * ecart * (aires[:, None] * n).sum(axis=0)
        ecarts_pression[nom] = ecart
    if nom == "secondary_air":
        debit_secondaire = -entier * debit.sum()
        T_secondaire = np.average(face.cell_data["temperature"], weights=np.abs(debit) + 1e-12)
        p_secondaire = np.average(face.cell_data["p"] - p_amb, weights=aires)
(moteur_vent,), _ = repere_vent(effort_moteur[None, :], alpha, beta)

# Propulsion installée : ce que le moteur apporte une fois déduits les efforts sur ses conduits et son tube
poussee_installee = -(moteur_vent + trainee_interne)
effort_net = trainee - poussee_installee  # dans l'axe du vent : positif si l'avion est freiné

# Qualité de l'air à la face compresseur, sur la face entière (en demi-avion, complétée par symétrie) :
# giration, angle de l'écoulement autour de l'axe du moteur, et distorsion DC60, écart entre la pression totale
# moyenne et celle du secteur de 60° le plus pauvre, rapporté à la pression dynamique moyenne de la face.
face = frontieres["engine_face"].compute_cell_sizes(length=False, volume=False).compute_normals(point_normals=False)
centres_face, aires_face, u_face = face.cell_centers().points, face["Area"], face.cell_data["U"]
rho_face = face.cell_data["rho"]
pt_face = face.cell_data["p"] - p_amb + 0.5 * rho_face * np.einsum("ij,ij->i", u_face, u_face)  # pression totale (Pa)
# Température de l'air avalé, pondérée par le débit : au-dessus de l'ambiante, le moteur réavale des gaz chauds
debit_face = rho_face * np.abs(np.einsum("ij,ij->i", u_face, face["Normals"])) * aires_face
T_face_moyenne = np.average(face.cell_data["temperature"], weights=debit_face + 1e-12)
T_face_max = face.cell_data["temperature"].max()
qualite = qualite_face(centres_face, aires_face, face["Normals"], u_face, pt_face, rho_face.mean(), demi_avion)
centres_face, aires_face, pt_face, centre_face = (qualite[k] for k in ("centres", "aires", "pt", "centre"))
giration, q_face, pt_moyenne, DC60 = (qualite[k] for k in ("giration", "q_face", "pt_moyenne", "DC60"))
# Même DC60 sur les relevés de la face des 500 dernières itérations (toutes les 10) : champ moyen et dispersion
# des instantanés, l'écoulement de l'entrée d'air pouvant osciller d'une itération à l'autre
releves = distorsion_releves(case, max(calcul["depart"], lecteur.time_values[-1] - 500), lecteur.time_values[-1],
                             face, p_amb, demi_avion)

# Températures de paroi (parois adiabatiques : température de l'air ou des gaz qui les lèchent), séparément sur la
# peau extérieure (structure, empennages, dans le panache) et sur les parois internes (tube de poussée)
T_paroi = paroi.cell_data["temperature"]
chaude_ext = np.argmax(np.where(interne, -np.inf, T_paroi))
chaude_int = np.argmax(np.where(interne, T_paroi, -np.inf))
T_ext_max, x_ext_max = T_paroi[chaude_ext], centres_paroi[chaude_ext, 0]
T_int_max, x_int_max = T_paroi[chaude_int], centres_paroi[chaude_int, 0]
aire_ext_chaude = entier * paroi["Area"][~interne & (T_paroi > 60)].sum()  # m² de peau extérieure au-dessus de 60 °C

# Avion complet seulement : efforts latéraux au centre de gravité (toutes les parois), dérive, dissymétries.
# Repère de la pièce : x vers l'arrière, y à droite, z vers le haut ; les signes sont ramenés aux conventions
# usuelles : force latérale positive vers la droite, roulis positif aile droite vers le bas, lacet positif nez à droite.
# Envergure de référence : envergure_ref de parametres.py.
lateral = None
if not demi_avion:
    effort = forces[-200:].mean(axis=0)
    moment_cg = moments[-200:].mean(axis=0) - np.cross([x_cg, 0, z_cg], effort)
    b_ref = calcul["envergure_ref"]
    lateral = dict(force_laterale=effort[1], roulis=-moment_cg[0], lacet=-moment_cg[2], envergure_ref=b_ref)
    lateral.update(Cy=lateral["force_laterale"] / (q * S_ref), Cl=lateral["roulis"] / (q * S_ref * b_ref),
                   Cn=lateral["lacet"] / (q * S_ref * b_ref))
    # Dérive : peau extérieure au-dessus de z = 150 mm, dans le plan de symétrie (sa racine, fondue dans le dos du
    # fuselage, n'est pas comptée). Effort de la dernière itération.
    derive = ~interne & (centres_paroi[:, 2] > 0.15) & (np.abs(centres_paroi[:, 1]) < 0.02)
    bras = centres_paroi[derive] - [x_cg, 0, z_cg]
    lateral.update(force_derive=efforts_faces[derive, 1].sum(),
                   lacet_derive=-np.cross(bras, efforts_faces[derive])[:, 2].sum())
    # Face compresseur : pression totale moyenne de chaque moitié, droite et gauche
    droite = centres_face[:, 1] > centre_face[1]
    lateral.update(pt_face_droite=np.average(pt_face[droite], weights=aires_face[droite]),
                   pt_face_gauche=np.average(pt_face[~droite], weights=aires_face[~droite]))
    lateral = {nom: float(valeur) for nom, valeur in lateral.items()}

# Débits par ouïe et par entrée d'air (surfaces de mesure de jet_revD_CFD_ouvertures.stl)
debits_surfaces, debit_ouies = debits_ouvertures(fluide, calcul["dossier_geometrie"], demi_avion) \
    if "dossier_geometrie" in calcul else ({}, None)


def par_degre(valeur):
    """Dérivée par degré de dérapage, en supposant la valeur nulle sans dérapage (avion symétrique)."""
    return f", soit {valeur / beta:+.5f} par degré" if beta else ""


aire = peau.compute_cell_sizes(length=False, volume=False)["Area"]
y = peau.cell_data["yPlus"]

bilan = "\n".join([
    f"Calcul : {', '.join(f'{nom} = {valeur}' for nom, valeur in calcul.items())}",
    "Aérodynamique externe (peau extérieure seule) :",
    f"  Traînée  = {trainee:.2f} N   Cx = {Cx:.4f}",
    f"  Portance = {portance:.2f} N   Cz = {Cz:.4f}   finesse = {portance / trainee:.2f}",
    f"  Moment de tangage au centre de gravité = {moment:.2f} N·m   Cm = {Cm:.4f} (positif : à cabrer)",
    f"  Coefficients rapportés à S = {S_ref} m² et à la corde {corde_ref} m",
    "Avion complet (toutes les parois, conduits et compartiments compris) : à utiliser pour comparer des géométries à ouïes",
    f"  Traînée des parois = {trainee_parois:.2f} N   Portance = {portance_parois:.2f} N   Cz = {Cz_parois:.4f}",
    f"  Moment de tangage au centre de gravité = {moment_parois:.2f} N·m   Cm = {Cm_parois:.4f}",
    "Propulsion, dans l'axe du vent :",
    f"  Poussée aux faces moteur : {-moteur_vent:.1f} N (jet, moins l'air avalé et la pression sur les deux faces)",
    *([f"  Pression des faces moyennée sur 200 itérations ; écart à la dernière : "
       + ", ".join(f"{nom} {ecart:+.0f} Pa" for nom, ecart in ecarts_pression.items())
       + ("  ATTENTION : pression de face instable, les parois internes (dernière itération) en souffrent aussi"
          if any(abs(e) > 2000 for e in ecarts_pression.values()) else "")] if ecarts_pression else []),
    f"  Traînée interne : {trainee_interne:.1f} N (pression et frottement sur les conduits et le tube de poussée)",
    f"  Poussée installée = poussée aux faces moteur - traînée interne = {poussee_installee:.1f} N",
    *([] if debit_secondaire is None else [
        f"  Air secondaire entré par le fond du tube de poussée : {debit_secondaire:.3f} kg/s, compté dans les faces moteur ; "
        f"prélevé à l'extérieur, il coûterait {debit_secondaire * U:.1f} N de plus ; "
        f"pression à son arrivée : {p_secondaire:+.0f} Pa par rapport à l'ambiante",
    ]),
    f"Effort net = traînée externe - poussée installée = {effort_net:+.1f} N (négatif : l'avion accélère)",
    f"Températures (jet à {calcul['T_jet']} °C en sortie de turbine, parois adiabatiques) :",
    f"  Air avalé à la face compresseur : {T_face_moyenne:.1f} °C en moyenne, {T_face_max:.1f} °C au plus chaud",
    *([] if T_secondaire is None else [f"  Air secondaire entrant au fond du tube de poussée : {T_secondaire:.1f} °C"]),
    f"  Parois internes (tube de poussée) : jusqu'à {T_int_max:.0f} °C (x = {x_int_max * 1e3:.0f} mm)",
    f"  Peau extérieure : jusqu'à {T_ext_max:.0f} °C (x = {x_ext_max * 1e3:.0f} mm), "
    f"{aire_ext_chaude * 1e4:.0f} cm² au-dessus de 60 °C",
    "Face compresseur :",
    f"  Giration : moyenne {np.average(giration, weights=aires_face):+.1f}°, moyenne en valeur absolue "
    f"{np.average(np.abs(giration), weights=aires_face):.1f}°, maximum {np.abs(giration).max():.1f}°"
    + (" (demi-avion : giration d'ensemble nulle par symétrie, seules les girations opposées des deux côtés"
       " apparaissent)" if demi_avion else ""),
    f"  Distorsion DC60 = {DC60:.3f} (pression totale moyenne {pt_moyenne:+.0f} Pa, "
    f"secteur de 60° le plus pauvre {qualite['pt_min_secteur']:+.0f} Pa, pression dynamique {q_face:.0f} Pa) "
    "sur la dernière itération",
    *([] if releves is None else [
        f"  DC60 sur {releves['n']} relevés (itérations {releves['premiere']} à {releves['derniere']}) : "
        f"champ moyen {releves['DC60_champ_moyen']:.3f} (pression totale moyenne {releves['pt_moyenne']:+.0f} Pa, "
        f"secteur le plus pauvre {releves['pt_min_secteur']:+.0f} Pa) ; instantanés {releves['DC60_moyenne']:.3f} "
        f"± {releves['DC60_ecart_type']:.3f}, de {releves['DC60_min']:.3f} à {releves['DC60_max']:.3f}",
    ]),
    *([] if lateral is None else [
        f"Efforts latéraux, avion complet, au centre de gravité (dérapage {beta:g}°, vent venant de la "
        f"{'droite' if beta >= 0 else 'gauche'}) ; envergure de référence {lateral['envergure_ref']:.3f} m :",
        f"  Force latérale = {lateral['force_laterale']:+.2f} N   Cy = {lateral['Cy']:+.4f}{par_degre(lateral['Cy'])}"
        " (positive vers la droite)",
        f"  Roulis = {lateral['roulis']:+.2f} N·m   Cl = {lateral['Cl']:+.5f}{par_degre(lateral['Cl'])}"
        " (positif : aile droite vers le bas ; stable en dérapage s'il est de signe opposé à β)",
        f"  Lacet = {lateral['lacet']:+.2f} N·m   Cn = {lateral['Cn']:+.5f}{par_degre(lateral['Cn'])}"
        " (positif : nez vers la droite ; stable en dérapage s'il est du signe de β)",
        f"  Dérive (au-dessus de z = 150 mm) : force latérale {lateral['force_derive']:+.2f} N, "
        f"lacet {lateral['lacet_derive']:+.2f} N·m",
        f"  Face compresseur : pression totale moyenne côté droit {lateral['pt_face_droite']:+.0f} Pa, "
        f"côté gauche {lateral['pt_face_gauche']:+.0f} Pa",
    ]),
    *([] if not debits_surfaces else [
        "Débits entrants par les surfaces de mesure (kg/s" + (", demi-avion : côté droit seul" if demi_avion else "")
        + ") : " + ", ".join(f"{nom} {debit:+.4f}" for nom, debit in debits_surfaces.items()),
        *([] if debit_ouies is None else [f"  Ouïes, total avion : {debit_ouies:+.4f} kg/s"]),
    ]),
    f"Stabilisation, sur toutes les parois : dérive de la traînée {derive_trainee:+.2f} N, de la portance {derive_portance:+.2f} N",
    f"y+ moyen = {np.average(y, weights=aire):.0f} : {100 * aire[y < 30].sum() / aire.sum():.0f} % de la surface sous 30, "
    f"{100 * aire[(y >= 30) & (y <= 100)].sum() / aire.sum():.0f} % entre 30 et 100, "
    f"{100 * aire[y > 100].sum() / aire.sum():.0f} % au-dessus",
    f"Cp sur la pièce : de {peau.cell_data['Cp'].min():.2f} à {peau.cell_data['Cp'].max():.2f}",
])
print(bilan)


# ---------------------------------------------------------------------------
# 3. Lignes de courant et coupes
# ---------------------------------------------------------------------------

# Zone proche de la pièce (le domaine complet est inutilement lourd à afficher)
centres = fluide.cell_centers().points
zone = np.array([bornes[0] - 0.5 * L, bornes[1] + [1.5 * L, 0.5 * L, 0.5 * L]])
proche = fluide.extract_cells(np.all((centres > zone[0]) & (centres < zone[1]), axis=1))


def lignes_de_courant(n_largeur):
    """Lignes de courant lâchées sur une grille en amont du nez, de n_largeur lignes en largeur.

    La grille a le même pas en hauteur et déborde de 5 % autour de la pièce : envergure complète,
    du dessous au sommet de la dérive.
    """
    n_hauteur = max(2, round(n_largeur * hauteur / largeur))
    gy, gz = np.meshgrid(bornes[0, 1] + largeur * np.linspace(-0.05, 1.05, n_largeur),
                         bornes[0, 2] + hauteur * np.linspace(-0.05, 1.05, n_hauteur))
    graines = pv.PolyData(np.column_stack([np.full(gy.size, bornes[0, 0] - 0.3 * L), gy.ravel(), gz.ravel()]))
    return symetrique(proche.streamlines_from_source(graines, vectors="U", max_length=3 * L))


lignes = lignes_de_courant(N_LARGEUR)

# Coupes de vitesse, recadrées près de la pièce pour ne pas la masquer
cadre = np.array([bornes[0] - 0.15 * L, bornes[1] + [L, 0.15 * L, 0.15 * L]]).T.ravel()
coupes = {
    "plan de symétrie": proche.slice(normal="y", origin=(0, 1e-4, 0)).clip_box(cadre, invert=False),
    "sillage": symetrique(  # L/4 derrière la pièce
        proche.slice(normal="x", origin=(bornes[1, 0] + 0.25 * L, 0, 0)).clip_box(cadre, invert=False).extract_surface()
    ),
}

# Échelles de couleur communes à la page web et à la fenêtre
echelles = {"Cp": dict(cmap="coolwarm", clim=[-1, 1]), "vitesse": dict(cmap="viridis", clim=[0, 1.3 * U]),
            "temperature": dict(cmap="inferno", clim=[0, calcul["T_jet"]])}
pression = dict(scalars="Cp", **echelles["Cp"])
vitesse = dict(scalars="vitesse", **echelles["vitesse"])
temperature = dict(scalars="temperature", **echelles["temperature"])


# ---------------------------------------------------------------------------
# 4. Sauvegardes
# ---------------------------------------------------------------------------

# Dans resultats/incidence_<alpha>/ :
#   bilan.txt           bilan chiffré affiché ci-dessus
#   bilan.json          les mêmes valeurs, relues par main.py pour tracer la polaire
#   trainee_interne_zones.txt  traînée interne et pression moyenne par zone (culots, cloisons)
#   visualisation.html  page web 3D à ouvrir dans un navigateur : pression, lignes de courant, coupes de vitesse
#                       et de température,
#                       à afficher ou masquer séparément
sorties = resultats / f"incidence_{alpha:04.1f}"
sorties.mkdir(parents=True, exist_ok=True)
(sorties / "bilan.txt").write_text(bilan + "\n", encoding="utf-8")
(sorties / "trainee_interne_zones.txt").write_text(zones_internes + "\n", encoding="utf-8")
(sorties / "bilan.json").write_text(json.dumps(dict(
    calcul, trainee=trainee, portance=portance, moment=moment, effort_normal=effort_normal, moment_nez=moment_nez,
    Cx=Cx, Cz=Cz, Cm=Cm, finesse=portance / trainee, poussee_installee=poussee_installee, effort_net=effort_net,
    trainee_parois=trainee_parois, portance_parois=portance_parois, moment_parois=moment_parois,
    Cz_parois=Cz_parois, Cm_parois=Cm_parois, derive_trainee=derive_trainee, derive_portance=derive_portance,
    debit_secondaire_mesure=debit_secondaire and float(debit_secondaire), DC60=float(DC60),
    p_secondaire=p_secondaire and float(p_secondaire),
    T_secondaire=T_secondaire and float(T_secondaire),
    giration_moyenne=float(np.average(np.abs(giration), weights=aires_face)), giration_max=float(np.abs(giration).max()),
    T_face_compresseur=float(T_face_moyenne), T_face_compresseur_max=float(T_face_max),
    T_paroi_interne_max=float(T_int_max), T_peau_max=float(T_ext_max), aire_peau_60C=float(aire_ext_chaude),
    debits_surfaces=debits_surfaces, debit_ouies=debit_ouies, **(lateral or {}),
    **({} if releves is None else {"releves_face": releves}),
)))

centre = bornes.mean(axis=0)
ecrire_page_web(
    sorties / "visualisation.html",
    objets={
        "Pression sur la pièce": (peau, "Cp", ["Cp", "yPlus", "temperature"], 1.0),
        "Lignes de courant": (lignes, "vitesse", ["vitesse", "Cp"], 1.0),
        "Coupe de vitesse : plan de symétrie": (coupes["plan de symétrie"], "vitesse", ["vitesse", "Cp"], 0.6),
        "Coupe de température : plan de symétrie": (coupes["plan de symétrie"], "temperature",
                                                    ["temperature", "vitesse"], 0.6),
        "Coupe de vitesse : sillage": (coupes["sillage"], "vitesse", ["vitesse", "Cp"], 0.6),
    },
    echelles=echelles,
    camera=(centre + L * np.array([1.1, -1.3, 0.8]), centre),  # vue de trois quarts arrière
)


# ---------------------------------------------------------------------------
# 5. Fenêtre interactive
# ---------------------------------------------------------------------------

# --sans-fenetre, ou calcul lancé par le bot Discord : pas de fenêtre qui surgit devant l'utilisateur
if "--sans-fenetre" in sys.argv or os.environ.get("RC_CFD_ARRIERE_PLAN"):
    sys.exit()


def barre(titre, x):
    return dict(title=titre + "\n", vertical=True, position_x=x, position_y=0.2, height=0.6, width=0.05,
                title_font_size=14, label_font_size=12, fmt="%.1f")


fenetre = pv.Plotter(window_size=(1600, 1000), title=f"Résultats CFD : incidence {alpha:g}°, {U:g} m/s")
fenetre.add_text(
    "Tourner : clic gauche   |   Déplacer : Maj + clic gauche ou clic molette   |   Zoomer : molette"
    "   |   Recentrer : R   |   Valeurs en un point : P au-dessus de la pièce",
    position="lower_edge", font_size=9,
)
fenetre.add_axes(viewport=(0.88, 0.04, 1.0, 0.22))

# Tout ce qui s'affiche ou se masque avec les cases à cocher
trait = dict(line_width=1, opacity=0.5)  # lignes de courant
acteurs = {
    "pression": fenetre.add_mesh(peau, scalar_bar_args=barre("Cp ", x=0.88), **pression),
    "pièce": fenetre.add_mesh(peau, color="dimgrey"),  # pièce en gris quand la pression est masquée
    "plan de symétrie": fenetre.add_mesh(coupes["plan de symétrie"], opacity=0.8,
                                         scalar_bar_args=barre("Vitesse (m/s) ", x=0.78), **vitesse),
    "température": fenetre.add_mesh(coupes["plan de symétrie"], opacity=0.8,
                                    scalar_bar_args=barre("Température (°C) ", x=0.68), **temperature),
    "sillage": fenetre.add_mesh(coupes["sillage"], opacity=0.8, show_scalar_bar=False, **vitesse),
    "lignes": fenetre.add_mesh(lignes, show_scalar_bar=False, **trait, **vitesse),
}
for nom in ("pièce", "plan de symétrie", "température", "sillage"):
    acteurs[nom].SetVisibility(False)


def afficher(nom, visible):
    acteurs[nom].SetVisibility(visible)
    if nom == "pression":
        acteurs["pièce"].SetVisibility(not visible)
    fenetre.render()


def case_a_cocher(rang, texte, nom):
    y = 60 + 45 * rang
    fenetre.add_checkbox_button_widget(lambda visible: afficher(nom, visible), value=bool(acteurs[nom].GetVisibility()),
                                       position=(20, y), size=30, border_size=2, color_on="seagreen", color_off="lightgrey")
    fenetre.add_text(texte, position=(62, y + 5), font_size=10)


case_a_cocher(4, "Pression sur la pièce", "pression")
case_a_cocher(3, "Lignes de courant", "lignes")
case_a_cocher(2, "Coupe de vitesse : plan de symétrie", "plan de symétrie")
case_a_cocher(1, "Coupe de température : plan de symétrie", "température")
case_a_cocher(0, "Coupe de vitesse : sillage", "sillage")


def regler_densite(n_largeur):
    """Recalcule les lignes de courant quand le curseur est relâché."""
    visible = acteurs["lignes"].GetVisibility()
    fenetre.remove_actor(acteurs["lignes"], render=False)
    acteurs["lignes"] = fenetre.add_mesh(lignes_de_courant(round(n_largeur)), show_scalar_bar=False,
                                         reset_camera=False, **trait, **vitesse)
    acteurs["lignes"].SetVisibility(visible)
    fenetre.render()


fenetre.add_slider_widget(regler_densite, rng=[11, 71], value=N_LARGEUR, title="Densité des lignes de courant",
                          pointa=(0.03, 0.92), pointb=(0.30, 0.92), interaction_event="end", fmt="%.0f",
                          style="modern", title_height=0.02)

# Touche P au-dessus de la pièce : pression et température locales
valeurs = fenetre.add_text("", position="upper_right", font_size=10)


def lire_point(point):
    i = peau.find_closest_point(point)
    cp = peau.point_data["Cp"][i]
    valeurs.SetText(3, f"x = {point[0]:.3f} m, y = {point[1]:.3f} m, z = {point[2]:.3f} m\n"
                       f"Cp = {cp:.2f}   pression = {cp * q:+.0f} Pa   "
                       f"température = {peau.point_data['temperature'][i]:.0f} °C")
    fenetre.render()


fenetre.enable_surface_point_picking(callback=lire_point, show_message=False, show_point=True, left_clicking=False)

fenetre.show()
