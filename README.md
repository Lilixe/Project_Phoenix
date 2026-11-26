# RC_CFD — chasseur miniature monoréacteur 1/7, révision J

Conception complète d'un avion de chasse miniature à micro-turbine réelle :
forme externe, aérodynamique CFD, implantation interne, charges, aéroélasticité,
thermique et fabrication.

| | |
|---|---|
| Envergure / longueur / hauteur | 1 400 / 1 998 / 485 mm |
| Surface, allongement | 0,878 m², 2,23 |
| Turbine | KingTech K-142G4, 140 N nominal |
| Masse selle pleine / cellules pleines | 9 914 g / 13 227 g |
| Poussée installée | 111,3 N à 50 m/s, 79,5 N à 104 m/s |
| V max / décrochage équilibré | 103 m/s · 371 km/h / 57 à 69 km/h |
| Virage soutenu à 130 km/h | 4,01 g, rayon 34 m |
| Marge statique | 6,97 % de MAC |
| **État** | **forme externe gelée, tous les postes de calcul fermés** |

## Organisation

| dossier | contenu |
|---|---|
| `geometrie/` | géométries CFD par révision, notes de révision, dossiers de calcul |
| `geometrie/CAO_revJ/` | **dossier CAO de fabrication** : 33 DXF de découpe, 14 pièces 3D, nomenclature cotée |
| `geometrie/geomE.py` | forme externe de référence (révision E2) — **socle de toute la géométrie** |
| `geometrie/generateurs_revJ/` | génération de la géométrie CFD rev J : corps, ouvertures, conditions aux limites, contrôles |
| `cas_openfoam/` | cas de calcul OpenFOAM *(non suivi : 3 Go)* |
| `archives/` | campagnes antérieures *(non suivi : 3 Go)* |
| `resultats/` | dépouillements |
| `outils/` | post-traitement : efforts, distorsion, ouvertures, pages web |
| `parametres.py` | paramètres de référence du post-traitement |
| `post_traitement.py` | extraction des efforts, moments, DC60, débits |
| `campagne.py`, `serie_*.ps1` | lancement et enchaînement des cas |

## Convention de repère

`x` de la pointe vers la tuyère (0 à 2 000 mm), `y` à droite, `z` vers le haut,
**zéro sur l'axe turbine**. Les moments sortent du post-traitement réduits à
**x = 1 191,5 mm** et doivent être transportés au CG réel (1 256,4 mm) :

> `Cm(x) = Cm(1191,5) + CN · (x − 1191,5) / 719,6`

## Documentation

Le dossier technique complet (66 documents) vit dans le projet Claude
« Modele avion RC ». Les quatre documents qui font foi :

- **REFERENCE-revJ-synthese-definitive** — tous les chiffres validés, et la table
  des valeurs périmées des documents antérieurs
- **ANNEXE-lexique-formules-et-conventions** — vocabulaire FR/EN, formules, unités,
  index des symboles
- **DOSSIER-CAO-revJ-modele-et-nomenclature** — géométrie, pièces, nomenclature cotée
- **placard-de-limitations-et-carte-de-premier-vol-revJ** — limitations de vol

## Régénérer la géométrie

Tous les scripts résolvent leurs chemins **relativement à leur propre
emplacement** : ils tournent depuis n'importe quel répertoire, sans
configuration. La chaîne part de `geometrie/geomE.py` (forme externe) ; la
révision J lui applique ses écarts dans `geometrie/CAO_revJ/geomJ.py`
(aile à z −20, anhédral 6°).

```
cd geometrie/generateurs_revJ
python cfdJ.py              # corps CFD + régions  -> geometrie/jet_revJ_CFD/
python ouverturesJ.py       # disques d'ouverture
python cl_jsonJ.py          # conditions aux limites
python verifJ.py <stl>      # étanchéité, disques de patch, connectivité
python chemin_revJ.py <stl> # les veines d'air sont-elles libres ?
```

Le dossier de fabrication se régénère de la même façon :

```
cd geometrie/CAO_revJ
python cao_dxf.py           # 33 DXF de découpe -> dxf/
python cao_3d.py            # 14 pièces 3D      -> 3d/
python nomenclature_cao.py  # nomenclature cotée
```

Dépendances : `cadquery`, `ezdxf`, `shapely`, `trimesh`, `numpy`, `scipy`.

## Ce qui n'est pas suivi par git

Les maillages binaires (`*.stl`, `*.step`), les cas OpenFOAM et les archives
représentent 7 Go : ils sont exclus et **régénérables par les scripts**.
Seule la géométrie de référence de la révision J est suivie, en **Git LFS**.

Les fichiers `discord_bot.json` et `discord_webhook.txt` contiennent des secrets
et sont exclus. Aucun jeton n'est en dur dans le code.

## Git LFS — à faire une fois après le clone

```
git lfs install
git lfs pull
```
