"""Polaire de la pièce : tableau et courbes des coefficients en fonction de l'incidence, foyer et marge statique.

Les coefficients portent sur la peau extérieure ; la propulsion (faces moteur, parois internes) est dans des
colonnes à part du tableau.
"""

import json     # bilans écrits par post_traitement.py
import pathlib  # chemins des fichiers

import matplotlib
matplotlib.use("Agg")  # figures écrites dans un fichier, sans fenêtre
import matplotlib.pyplot as plt  # courbes
import numpy as np               # calcul numérique


def ecrire_polaire(resultats, x_ba_mac):
    """Rassemble les bilan.json de resultats/incidence_*/ dans polaire.csv, polaire.png et polaire.txt.

    x_ba_mac : position du bord d'attaque de la corde de référence depuis le nez (m), pour situer le foyer.
    """
    resultats = pathlib.Path(resultats)
    bilans = sorted((json.loads(f.read_text()) for f in resultats.glob("incidence_*/bilan.json")),
                    key=lambda b: b["alpha"])
    colonnes = ["alpha", "Cz", "Cx", "finesse", "Cm", "portance", "trainee", "moment", "poussee_installee",
                "effort_net", "trainee_parois", "derive_portance", "derive_trainee"]
    with open(resultats / "polaire.csv", "w", encoding="utf-8") as tableau:
        tableau.write(";".join(colonnes) + "\n")
        for b in bilans:
            tableau.write(";".join(f"{b[c]:.6g}" for c in colonnes) + "\n")

    resume = ["Polaire : " + ", ".join(f"α = {b['alpha']:g}° → Cz = {b['Cz']:.3f}, Cx = {b['Cx']:.4f}" for b in bilans)]
    if len(bilans) >= 2:
        # Foyer : point autour duquel le moment ne dépend pas de l'incidence.
        # Avec les moments pris au nez (x = 0), x_foyer = -d(moment au nez) / d(effort normal).
        pente = np.polyfit([b["effort_normal"] for b in bilans], [b["moment_nez"] for b in bilans], 1)[0]
        x_foyer, x_cg, corde = -pente, bilans[0]["x_cg"], bilans[0]["corde_ref"]
        meilleur = max(bilans, key=lambda b: b["finesse"])
        resume += [
            f"Foyer estimé à x = {x_foyer:.3f} m du nez, soit {100 * (x_foyer - x_ba_mac) / corde:.1f} % de la corde de référence",
            f"Centre de gravité à x = {x_cg:.4f} m, soit {100 * (x_cg - x_ba_mac) / corde:.1f} % de la corde de référence",
            f"Marge statique : {100 * (x_foyer - x_cg) / corde:.1f} % (positive : avion stable)",
            f"Finesse maximale calculée : {meilleur['finesse']:.2f} à α = {meilleur['alpha']:g}°",
        ]
    (resultats / "polaire.txt").write_text("\n".join(resume) + "\n", encoding="utf-8")
    print("\n".join(resume))

    # Une courbe par grandeur
    alpha = [b["alpha"] for b in bilans]
    figure, axes = plt.subplots(2, 2, figsize=(11, 7.5), sharex=True)
    for axe, cle, titre in zip(axes.flat, ("Cz", "Cx", "finesse", "Cm"), (
        "Portance : Cz", "Traînée externe : Cx", "Finesse : Cz / Cx", "Moment de tangage au centre de gravité : Cm",
    )):
        axe.plot(alpha, [b[cle] for b in bilans], color="#2a6fb0", linewidth=2, marker="o", markersize=8)
        axe.set_title(titre, loc="left", fontsize=11)
        axe.grid(color="#dddddd", linewidth=0.8)
        axe.spines[["top", "right"]].set_visible(False)
        axe.set_xticks(alpha)
    for axe in axes[1]:
        axe.set_xlabel("Incidence α (degrés)")
    figure.suptitle(f"Polaire à {bilans[0]['U']:g} m/s : coefficients rapportés à S = {bilans[0]['S_ref']:g} m² "
                    f"et à la corde {bilans[0]['corde_ref']:g} m, efforts sur la peau extérieure",
                    x=0.02, ha="left", fontsize=12)
    figure.tight_layout()
    figure.savefig(resultats / "polaire.png", dpi=130)
    plt.close(figure)
