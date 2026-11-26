"""Comparatif de la campagne rev E et notification Discord.

    python recap_revE.py            comparatif V1P, V2A, éjecteur, scellé : écrit dans archives\\recap_revE.txt et envoyé
    python recap_revE.py "texte"    envoie seulement ce texte (échec de la série)
"""

import json
import pathlib
import sys
import urllib.request

ARCHIVES = pathlib.Path("archives")
# Pressions de paroi (zones du post-traitement) et débit à x = 1700 mesurés le 2026-11-02 ; les champs ne sont plus là
REFERENCES = {
    "V1P": dict(dossier="2026-10-20_18h38_V1P_50ms_0deg_zones", debit_tube=0.5363, debit_jet=0.2352,
                p_avant=-1879, p_arriere=-2456, p_tube=-2322, moteur="P100-RX"),
    "V2A": dict(dossier="2026-11-02_14h21_V2A_50ms_0deg", debit_tube=0.3677, debit_jet=0.2352,
                p_avant=273, p_arriere=182, p_tube=1772, moteur="P100-RX"),
}


def discord(texte):
    """Message dans le salon du bot si discord_bot.json le permet, sinon par le webhook (comme campagne.py)."""
    entetes = {"Content-Type": "application/json", "User-Agent": "DiscordBot (RC_CFD, 1.0)"}
    bot = json.loads(pathlib.Path("discord_bot.json").read_text(encoding="utf-8")) \
        if pathlib.Path("discord_bot.json").exists() else {}
    if bot.get("token") and bot.get("salon"):
        adresse = f"https://discord.com/api/v10/channels/{int(bot['salon'])}/messages"
        entetes["Authorization"] = f"Bot {bot['token']}"
    else:
        adresse = pathlib.Path("discord_webhook.txt").read_text().strip()
    requete = urllib.request.Request(adresse, data=json.dumps({"content": texte[:1900]}).encode(), headers=entetes)
    urllib.request.urlopen(requete, timeout=20)


def pression_zone(dossier, debut):
    """Pression moyenne de la ligne de trainee_interne_zones qui commence par debut."""
    fichier = dossier / "trainee_interne_zones_decalees_50mm.txt"
    for ligne in fichier.read_text(encoding="utf-8").splitlines():
        if ligne.startswith(debut):
            return float(ligne.split("p moyen")[1].split("Pa")[0])
    return float("nan")


def colonne(nom, bilan, debit_tube, debit_jet, p_avant, p_arriere, p_tube, moteur, baie=None):
    return dict(nom=nom, moteur=moteur, net=bilan["effort_net"], trainee=bilan["trainee"],
                parois=bilan["trainee_parois"], poussee=bilan["poussee_installee"],
                interne=bilan["trainee_parois"] - bilan["trainee"], Cx=bilan["Cx"], Cz=bilan["Cz"], Cm=bilan["Cm"],
                sec=debit_tube - debit_jet, tube=debit_tube, baie=baie, p_av=p_avant, p_ar=p_arriere, p_tu=p_tube,
                T_peau=bilan["T_peau_max"], aire60=bilan["aire_peau_60C"] * 1e4, T_int=bilan["T_paroi_interne_max"],
                T_face=bilan["T_face_compresseur"], DC60=bilan["DC60"], derive=bilan["derive_trainee"])


if len(sys.argv) > 1:
    discord(sys.argv[1])
    sys.exit()

colonnes = []
for nom, r in REFERENCES.items():
    bilan = json.loads((ARCHIVES / r["dossier"] / "incidence_00.0" / "bilan.json").read_text(encoding="utf-8"))
    colonnes.append(colonne(nom, bilan, r["debit_tube"], r["debit_jet"], r["p_avant"], r["p_arriere"], r["p_tube"], r["moteur"]))
for nom in ("ejecteur", "scelle"):
    dossier = sorted(ARCHIVES.glob(f"*_revE_{nom}_50ms_0deg"))[-1]
    bilan = json.loads((dossier / "incidence_00.0" / "bilan.json").read_text(encoding="utf-8"))
    m = json.loads((dossier / "mesures_revE.json").read_text(encoding="utf-8"))
    p = [pression_zone(dossier, debut) for debut in ("Plénum avant", "Plénum arrière", "Tube de poussée")]
    colonnes.append(colonne(f"E {nom}", bilan, m["debit_tube"], m["debit_jet"], *p, "K-142G4",
                            m["sortie_baie"] and m["sortie_baie"]["debit"]))

LIGNES = [("Moteur", "moteur", "{}"), ("Effort net (N)", "net", "{:+.2f}"), ("Poussée installée (N)", "poussee", "{:.2f}"),
          ("Traînée externe (N)", "trainee", "{:.2f}"), ("Traînée interne (N)", "interne", "{:.2f}"),
          ("Traînée parois (N)", "parois", "{:.2f}"), ("Cx", "Cx", "{:.4f}"), ("Cz", "Cz", "{:.4f}"), ("Cm", "Cm", "{:+.4f}"),
          ("Débit tube x1700 (kg/s)", "tube", "{:.4f}"), ("Débit secondaire (kg/s)", "sec", "{:.4f}"),
          ("Débit sortie baie (kg/s)", "baie", "{:.4f}"), ("p plénum avant (Pa)", "p_av", "{:+.0f}"),
          ("p plénum arrière (Pa)", "p_ar", "{:+.0f}"), ("p tube (Pa)", "p_tu", "{:+.0f}"),
          ("T peau max (°C)", "T_peau", "{:.0f}"), ("Peau > 60 °C (cm²)", "aire60", "{:.1f}"),
          ("T paroi interne (°C)", "T_int", "{:.0f}"), ("T face compresseur (°C)", "T_face", "{:.1f}"),
          ("DC60", "DC60", "{:.3f}"), ("Dérive traînée (N)", "derive", "{:+.2f}")]

texte = [f"{'0°, 50 m/s':<25}" + "".join(f"{c['nom']:>11}" for c in colonnes)]
for libelle, cle, forme in LIGNES:
    texte.append(f"{libelle:<25}" + "".join(f"{('-' if c[cle] is None else forme.format(c[cle])):>11}" for c in colonnes))
tableau = "\n".join(texte)
(ARCHIVES / "recap_revE.txt").write_text(tableau + "\n", encoding="utf-8")
print(tableau)
discord("[OK] RC_CFD : campagne rev E terminée")
discord(f"```\n{tableau}\n```")
discord("Attention : rev E a la K-142G4 (140 N, 0,322 kg/s), V1P et V2A la P100-RX (100 N, 0,23 kg/s) : les efforts ne se comparent "
        "pas directement. Références (S, corde, centre de gravité) de la rev D, Cm rev E à prendre avec prudence. "
        "Détail : archives\\recap_revE.txt")
