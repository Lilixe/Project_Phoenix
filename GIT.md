# Dépôt git — mode d'emploi

Dépôt initialisé le 26/11/2026 à la racine `RC_CFD`. Branche **`main`**.
**149 fichiers suivis, 2,3 Mo.**

## Ce qui est suivi

Scripts de géométrie, d'implantation, de charges, de modes et de flottement ;
dossier CAO Phoenix (33 DXF, 14 pièces 3D, nomenclature) ; notes de révision et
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

**2. Pousser vers le dépôt distant**

Le remote est déjà enregistré :

```
origin  https://github.com/Lilixe/Project_Phoenix.git
```

```powershell
git push -u origin main
```

> Au 26/11, une lecture sans identifiants de ce dépôt renvoie
> « Repository not found ». Sur GitHub cela signifie **soit qu'il n'existe pas
> encore, soit qu'il est privé** — la réponse est la même dans les deux cas, pour
> ne pas révéler l'existence d'un dépôt privé. S'il n'existe pas encore,
> créez-le **en privé** et sans README ni .gitignore automatiques : le dépôt
> local en a déjà, et un fichier initial côté GitHub ferait rejeter le push.

## Règles de travail

- Ne jamais forcer l'ajout d'un maillage : `git add -f` sur un `.stl` ou un
  `.step` le fige dans l'historique pour toujours.
- Les deux fichiers de secrets restent sur disque et hors du dépôt. Si un jour
  ils y entrent par accident, **changer le jeton Discord** — le retirer de
  l'historique ne suffit pas.
- Après toute régénération de la CAO, `geometrie/CAO_Phoenix/` est entièrement
  reconstructible : `python cao_dxf.py`, puis `cao_3d.py`, puis
  `nomenclature_cao.py` — `geomPhoenix.py` est un module, il ne se lance pas seul.
- Ne jamais valider un commit qui touche `geometrie/CAO_Phoenix/reference/` depuis
  une machine **sans git-lfs installé** : le filtre de nettoyage ne tournerait
  pas et les 21 Mo de maillage entreraient en clair dans l'historique. Sur une
  telle machine les deux fichiers apparaissent en permanence comme modifiés ;
  c'est normal, il n'y a rien à valider. Vérifier avec `git lfs status`.
- Les scripts n'ont plus aucun chemin absolu : ils se repèrent par
  `__file__`. Ne pas réintroduire de chemin en dur, sinon le dépôt redevient
  inutilisable sur une autre machine.
