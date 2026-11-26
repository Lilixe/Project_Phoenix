# Dépôt git — mode d'emploi

Dépôt initialisé le 26/11/2026 à la racine `RC_CFD`. Branche **`main`**.
**149 fichiers suivis, 2,3 Mo.**

## Ce qui est suivi

Scripts de géométrie, d'implantation, de charges, de modes et de flottement ;
dossier CAO rev J (33 DXF, 14 pièces 3D, nomenclature) ; notes de révision et
dépouillements ; post-traitement OpenFOAM et scripts de série.

## Ce qui ne l'est pas, et pourquoi

| exclu | volume | raison |
|---|---|---|
| `*.stl`, `*.step`, `*.gz`, `*.zip`, `*.npy` | 1,2 Go | maillages régénérables par les scripts |
| `cas_openfoam/`, `archives/` | 6 Go | cas de calcul, reproductibles |
| `.venv/`, `__pycache__/` | — | environnement local |
| `discord_bot.json`, `discord_webhook.txt` | — | **secrets** |
| `resultats/*/visualisation.html`, `outils/ParaViewGlance.html` | 59 Mo | sorties ParaView générées |

**Aucun jeton n'est en dur dans le code** : `bot_discord.py`, `campagne.py` et
`recap_revE.py` lisent leurs identifiants depuis les deux fichiers exclus. Rien
de sensible n'est entré dans l'historique — vérifié après le commit.

## Deux choses restent à faire, depuis Windows

**1. La géométrie de référence, en Git LFS**

```powershell
.\AJOUTER_GEOMETRIE_LFS.ps1
```

**2. Le dépôt distant**

```powershell
git remote add origin <URL-DU-DEPOT>
git push -u origin main
```

> Pensez à créer le dépôt distant **en privé** : le dossier contient la
> conception complète d'un modèle réduit à turbine réelle.

## Règles de travail

- Ne jamais forcer l'ajout d'un maillage : `git add -f` sur un `.stl` ou un
  `.step` le fige dans l'historique pour toujours.
- Les deux fichiers de secrets restent sur disque et hors du dépôt. Si un jour
  ils y entrent par accident, **changer le jeton Discord** — le retirer de
  l'historique ne suffit pas.
- Après toute régénération de la CAO, `geometrie/CAO_revJ/` est entièrement
  reconstructible : `python geomJ.py`, `cao_dxf.py`, `cao_3d.py`.
