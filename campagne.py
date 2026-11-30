"""Campagne d'essais automatiques : un calcul par valeur d'un paramètre, à une incidence, arrêté à la stabilisation.

    python campagne.py ejecteur

Chaque essai lance main.py --pilote avec ses paramètres (transmis par la variable d'environnement RC_CFD_ESSAI,
parametres.py n'est pas modifié), puis archive ses résultats dans archives/campagne_<nom>/ et ajoute une ligne
au tableau essais.csv. Le maillage n'est fait qu'une fois si la géométrie ne change pas d'un essai à l'autre.
Après une interruption, relancer la même commande : les essais déjà dans essais.csv ne sont pas refaits.
Notification Discord à chaque essai : dans le salon du bot (discord_bot.json), sinon par discord_webhook.txt.
"""

import csv          # tableau des essais
import datetime     # heures dans le journal
import json         # paramètres de l'essai, bilans
import os           # variable d'environnement de l'essai
import pathlib      # chemins des fichiers
import shutil       # archivage
import subprocess   # lancement de main.py
import sys          # interpréteur Python courant
import urllib.request  # envoi Discord

import numpy as np    # calcul numérique
import pyvista as pv  # lecture des champs pour le bilan du tube de poussée


ZONE_COMPARTIMENT = [[1250, -115, -105], [1600, 115, 105]]  # zone fine des calculs d'ouïes (mm)

CAMPAGNES = {
    # Courbe de l'éjecteur : débit d'air secondaire imposé à l'anneau au fond du tube de poussée (écope B), à 0°,
    # jet chaud. Donne l'effort net et la dépression au fond du tube en fonction du débit entraîné.
    "ejecteur": dict(
        communs=dict(stl_cfd="geometrie/jet_revD_CFD_regions_ecope_B.stl", zone_fine=ZONE_COMPARTIMENT,
                     incidences=[0], iterations_pilote=2000, portance_suivie=False),
        variable="debit_secondaire",
        valeurs=[0.0, 0.05, 0.10, 0.15, 0.20, 0.30, 0.40, 0.50, 0.60],
    ),
    # Géométries à ouïes : l'air de refroidissement entre par les ouïes et le compartiment moteur, aspiré par le jet,
    # à 0°, jet chaud. Ajouter une géométrie à la liste pour la comparer aux précédentes.
    "ouies": dict(
        communs=dict(zone_fine=ZONE_COMPARTIMENT, incidences=[0], U=50.0, iterations_pilote=3000,
                     portance_suivie=False, debit_secondaire=None),
        variable="stl_cfd",
        valeurs=["geometrie/jet_revD_CFD_ouies_V1H/jet_revD_CFD_regions_ouies_V1H.stl",
                 "geometrie/jet_revD_CFD_ouies_V1J/jet_revD_CFD_regions_ouies_V1J.stl",
                 "geometrie/jet_revD_CFD_ouies_V1H_N3V1/jet_revD_CFD_regions_ouies_V1H_N3V1.stl",
                 "geometrie/jet_revD_CFD_ouies_V1P/jet_revD_CFD_regions_ouies_V1P.stl",
                 "geometrie/jet_revD_CFD_ouies_V1Q/jet_revD_CFD_regions_ouies_V1Q.stl"],
    ),
    # Mêmes essais en maillage fin (maille de surface L/1024), dans un tableau séparé : leurs efforts ne se comparent
    # à ceux de la campagne ouies qu'après avoir mesuré l'effet du maillage sur une même géométrie
    "ouies_fin": dict(
        communs=dict(zone_fine=ZONE_COMPARTIMENT, incidences=[0], U=50.0, iterations_pilote=3000,
                     portance_suivie=False, debit_secondaire=None, maillage_fin=True),
        variable="stl_cfd",
        valeurs=["geometrie/jet_revD_CFD_ouies_V1R/jet_revD_CFD_regions_ouies_V1R.stl"],
    ),
    # Premier aperçu du Phoenix en incidence, moteur K-142G4 (réglages de serie_revH.ps1), 50 m/s : chaque
    # incidence repart des champs de la précédente, au plus 1000 itérations (3500 à 0°). Tuyère directe, écopes de
    # 14 mm sur les ouïes : zone fine de la rev G (écopes de 26 mm), qui les contient
    "Phoenix": dict(
        communs=dict(stl_cfd="geometrie/jet_Phoenix_CFD/jet_Phoenix_CFD_regions_directe_marque.stl",
                     zone_fine=[[1300, -115, -125], [1680, 115, 118]], demi_avion=True, derapage=0, maillage_fin=False,
                     U=50.0, debit_secondaire=None, debit_air=0.322, debit_jet=0.3293, vitesse_jet=416.4, T_jet=750,
                     iterations_pilote=1000, portance_suivie=True),
        variable="incidences",
        valeurs=[[0], [6], [9], [12], [15], [18], [21]],
        particuliers={"[0]": dict(iterations_pilote=3500)},  # réglages propres à une valeur, clé : cle(valeur)
    ),
}

COLONNES = ["valeur", "iterations", "effort_net", "effort_net_captation", "trainee", "trainee_interne",
            "poussee_installee", "debit_secondaire_mesure", "p_secondaire", "debit_tube", "T_tube_moyenne",
            "T_tube_max", "T_paroi_interne_max", "debit_ouies", "derive_trainee", "heure_fin"]


def cle(valeur):
    """Valeur du paramètre comparable entre le tableau et la liste : nombre si possible, sinon texte."""
    try:
        return float(valeur)
    except (TypeError, ValueError):
        return str(valeur)


def discord(texte):
    """Message Discord (1900 caractères au plus) : dans le salon du bot, au nom du bot, si discord_bot.json donne
    un jeton et un salon (le bot n'a pas besoin d'être lancé) ; sinon par le webhook de discord_webhook.txt ;
    rien si aucun des deux n'existe."""
    entetes = {"Content-Type": "application/json", "User-Agent": "DiscordBot (RC_CFD, 1.0)"}
    bot = json.loads(pathlib.Path("discord_bot.json").read_text(encoding="utf-8")) \
        if pathlib.Path("discord_bot.json").exists() else {}
    if bot.get("token") and bot.get("salon"):
        adresse = f"https://discord.com/api/v10/channels/{int(bot['salon'])}/messages"
        entetes["Authorization"] = f"Bot {bot['token']}"
    elif pathlib.Path("discord_webhook.txt").exists():
        adresse = pathlib.Path("discord_webhook.txt").read_text().strip()
    else:
        return
    requete = urllib.request.Request(adresse, data=json.dumps({"content": texte[:1900]}).encode(), headers=entetes)
    try:
        urllib.request.urlopen(requete, timeout=20)
    except OSError as erreur:
        print(f"Discord : échec de l'envoi ({erreur})")


def discord_long(texte):
    """Texte long envoyé en plusieurs messages Discord, coupés entre deux lignes, chacun dans un bloc de code."""
    morceau = ""
    for ligne in texte.splitlines():
        if len(morceau) + len(ligne) + 1 > 1880:
            discord(f"```\n{morceau}```")
            morceau = ""
        morceau += ligne + "\n"
    if morceau.strip():
        discord(f"```\n{morceau}```")


def comparaison(tableau):
    """Tableau de tous les essais de la campagne, du meilleur effort net au moins bon, pour Discord."""
    with tableau.open(encoding="utf-8") as f:
        essais = sorted(csv.DictReader(f, delimiter=";"), key=lambda e: float(e["effort_net"]))
    lignes = ["essai | effort net | traînée ext. | traînée int. | ouïes | mélange | itérations"]
    for e in essais:
        nom_essai = pathlib.Path(e["valeur"]).stem.removeprefix("jet_revD_CFD_regions_") if "/" in e["valeur"] else e["valeur"]
        lignes.append(f"{nom_essai} | {float(e['effort_net']):+.1f} N | {float(e['trainee']):.1f} N | "
                      f"{float(e['trainee_interne']):.1f} N | {e.get('debit_ouies') or '-'} kg/s | "
                      f"{float(e['T_tube_moyenne']):.0f} °C | {e['iterations']}")
    return "```\n" + "\n".join(lignes) + "\n```"


def bilan_tube(case, x=1.70):
    """Débit, température moyenne (pondérée par le débit) et maximale dans la section du tube de poussée en x (m)."""
    lecteur = pv.POpenFOAMReader(str(case / "case.foam"))
    lecteur.set_active_time_value(lecteur.time_values[-1])
    calcul = json.loads((case / "parametres.json").read_text())
    coupe = lecteur.read()["internalMesh"].slice(normal="x", origin=(x, 0, 0))
    tube = coupe.connectivity("closest", closest_point=(x, 0.001, 0.0)).compute_cell_sizes(length=False, volume=False)
    debits = tube.cell_data["rho"] * tube.cell_data["U"][:, 0] * tube["Area"]
    T = tube.cell_data["T"] - 273.15
    return ((2 if calcul["demi_avion"] else 1) * debits.sum(), np.average(T, weights=np.abs(debits) + 1e-12), T.max())


def debit_ouies(case, stl_cfd):
    """Débit d'air entrant par les ouïes (kg/s, avion entier), ou None si la géométrie n'en a pas.

    Les surfaces de mesure vent_* et bleed_* sont dans jet_revD_CFD_ouvertures.stl, à côté du STL de la géométrie ;
    la vitesse et la masse volumique y sont sondées au centre de chaque triangle, le flux compté vers l'intérieur.
    """
    from outils.ouvertures import debits_ouvertures  # noqa: E402 (import local : seul ce bilan en a besoin)
    if not stl_cfd or not pathlib.Path(stl_cfd).with_name("jet_revD_CFD_ouvertures.stl").exists():
        return None
    calcul = json.loads((case / "parametres.json").read_text())
    lecteur = pv.POpenFOAMReader(str(case / "case.foam"))
    lecteur.set_active_time_value(lecteur.time_values[-1])
    fluide = lecteur.read()["internalMesh"]
    return debits_ouvertures(fluide, pathlib.Path(stl_cfd).parent, calcul["demi_avion"], ("vent_", "bleed_"))[1]


def heure():
    return datetime.datetime.now().strftime("%H:%M")


nom = sys.argv[1]
campagne = CAMPAGNES[nom]
dossier = pathlib.Path("archives") / f"campagne_{nom}"
dossier.mkdir(parents=True, exist_ok=True)
tableau = dossier / "essais.csv"
faites = set()
if tableau.exists():
    with tableau.open(encoding="utf-8") as f:
        faites = {cle(ligne["valeur"]) for ligne in csv.DictReader(f, delimiter=";")}
a_faire = [v for v in campagne["valeurs"] if cle(v) not in faites]
journal = dossier / "campagne.log"

print(f"Campagne {nom} : {campagne['variable']} = {a_faire} ({len(faites)} essai(s) déjà faits)")
discord(f"RC_CFD : campagne {nom} lancée à {heure()}, {campagne['variable']} = {a_faire}")

for numero, valeur in enumerate(a_faire, 1):
    essai = dict(campagne["communs"], **{campagne["variable"]: valeur},
                 **campagne.get("particuliers", {}).get(cle(valeur), {}))
    # Surfaces de mesure : le post-traitement ne lit que jet_revD_CFD_ouvertures.stl, les révisions récentes livrent
    # jet_rev<X>_CFD_ouvertures.stl : copie sous le nom attendu
    dossier_stl = pathlib.Path(essai["stl_cfd"]).parent if essai.get("stl_cfd") else None
    if dossier_stl and not (dossier_stl / "jet_revD_CFD_ouvertures.stl").exists():
        for livre in dossier_stl.glob("jet_rev*_CFD_ouvertures.stl"):
            shutil.copy(livre, dossier_stl / "jet_revD_CFD_ouvertures.stl")
            break
    print(f"===== {heure()} essai {numero}/{len(a_faire)} : {campagne['variable']} = {valeur}")
    with journal.open("a", encoding="utf-8") as sortie:
        sortie.write(f"\n===== {heure()} {campagne['variable']} = {valeur}\n")
        sortie.flush()
        execution = subprocess.run([sys.executable, "-u", "main.py", "--pilote"], stdout=sortie,
                                   stderr=subprocess.STDOUT, env=dict(os.environ, RC_CFD_ESSAI=json.dumps(essai),
                                                                      PYTHONIOENCODING="utf-8"))
    if execution.returncode != 0:
        discord(f"[ECHEC] RC_CFD : campagne {nom}, essai {campagne['variable']} = {valeur} arrêté à {heure()} "
                f"(voir {journal})")
        sys.exit(f"main.py a échoué pour {campagne['variable']} = {valeur} : voir {journal}")

    # Archive de l'essai, puis ligne du tableau
    resultat = pathlib.Path("resultats") / f"incidence_{essai['incidences'][0]:04.1f}"
    archive = dossier / f"{campagne['variable']}_{pathlib.Path(valeur).stem if isinstance(valeur, str) else valeur}"
    shutil.rmtree(archive, ignore_errors=True)
    shutil.copytree(resultat, archive)
    shutil.copytree(pathlib.Path("cas_openfoam") / "postProcessing", archive / "postProcessing")
    bilan = json.loads((archive / "bilan.json").read_text())
    # dernière itération dont les champs ont servi au bilan (les fichiers d'efforts peuvent aller plus loin
    # après une interruption, et un redémarrage écrit force_0.dat à côté de force.dat)
    derniere = max(int(d.name) for d in pathlib.Path("cas_openfoam").iterdir() if d.name.isdigit())
    debit_tube, T_tube, T_tube_max = bilan_tube(pathlib.Path("cas_openfoam"))
    debit_mesure = bilan["debit_secondaire_mesure"] or 0.0
    ligne = dict(
        valeur=valeur, iterations=derniere - bilan["depart"], effort_net=bilan["effort_net"],
        # l'air secondaire entre au repos : s'il est pris à l'extérieur en vol, il faut le ramener à la vitesse de l'avion
        effort_net_captation=bilan["effort_net"] + debit_mesure * bilan["U"],
        trainee=bilan["trainee"], trainee_interne=bilan["trainee_parois"] - bilan["trainee"],
        poussee_installee=bilan["poussee_installee"], debit_secondaire_mesure=debit_mesure,
        p_secondaire=bilan["p_secondaire"], debit_tube=debit_tube, T_tube_moyenne=T_tube, T_tube_max=T_tube_max,
        T_paroi_interne_max=bilan["T_paroi_interne_max"],
        debit_ouies=debit_ouies(pathlib.Path("cas_openfoam"), essai.get("stl_cfd", "")),
        derive_trainee=bilan["derive_trainee"], heure_fin=heure(),
    )
    colonnes = COLONNES  # un tableau déjà commencé garde ses colonnes
    if tableau.exists():
        with tableau.open(encoding="utf-8") as f:
            colonnes = next(csv.reader(f, delimiter=";"))
    with tableau.open("a", encoding="utf-8", newline="") as f:
        ecriture = csv.DictWriter(f, fieldnames=colonnes, delimiter=";", extrasaction="ignore")
        if colonnes is COLONNES:
            ecriture.writeheader()
        ecriture.writerow({k: f"{v:.4g}" if isinstance(v, float) else v for k, v in ligne.items()})

    resume = (f"{campagne['variable']} = {valeur} : {ligne['iterations']} itérations, effort net {ligne['effort_net']:+.1f} N"
              + (f" ({ligne['effort_net_captation']:+.1f} N avec la captation), pression au fond du tube "
                 f"{ligne['p_secondaire']:+.0f} Pa" if ligne["p_secondaire"] is not None else "")
              + ("" if ligne["debit_ouies"] is None else f", ouïes {ligne['debit_ouies']:.3f} kg/s")
              + f", mélange à x = 1,70 m : {T_tube:.0f} °C")
    print(f"      {heure()} {resume}")
    discord(f"RC_CFD : campagne {nom}, essai {numero}/{len(a_faire)} fini à {heure()}\n{resume}")
    # bilan complet de l'essai, sans la ligne des paramètres du calcul (trop longue, identique d'un essai à l'autre)
    detail = "\n".join(l for l in (archive / "bilan.txt").read_text(encoding="utf-8").splitlines()
                        if not l.startswith("Calcul :"))
    discord(f"Bilan détaillé, {pathlib.Path(str(valeur)).stem} :")
    discord_long(detail)

discord(f"[OK] RC_CFD : campagne {nom} terminée à {heure()}, tableau dans {tableau}\n{comparaison(tableau)}")
print(f"Campagne {nom} terminée : {tableau}")
