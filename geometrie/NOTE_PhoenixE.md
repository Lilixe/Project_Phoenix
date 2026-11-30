# PhoenixE — Phoenix avec elevons braqués (07/11/2026)

Dossier `geometrie\jet_PhoenixE_CFD_elevons_8deg_releves\`. **Tout est rigoureusement identique à le Phoenix
sauf les elevons** : même fuselage, même entrée plaquée, même tuyère directe, mêmes
surfaces de mesure, même disque `jet_inlet`. Les deux calculs sont donc soustractibles
terme à terme.

| fichier | rôle |
|---|---|
| `jet_PhoenixE_elevons8_regions_marque.stl` | corps, zones marquées `corps` / `engine_face` / `jet_inlet` |
| `jet_PhoenixE_elevons8_ouvertures.stl` | 21 surfaces de mesure, identiques au Phoenix |
| `CL_ecoulement_interne_PhoenixE.json` | fiche de conditions limites + bloc `elevons` |
| `jet_PhoenixE_elevons8_regions_step.zip` | STEP du corps |
| `VERIFICATION_PhoenixE.txt` | sortie brute des contrôles |

## 1. Le braquage

**−8,0°, bord de fuite vers le haut** (à cabrer), sur les deux demi-ailes.

| | valeur |
|---|---|
| Emprise | y 130 à 686 mm, nervure de 10 mm (y 300-310) comprise |
| Charnière | 78 % de corde |
| Raccord | rotation progressive (smoothstep) sur 2 × 6 % de corde — **surface continue, pas de fente** |
| Décrochement aux extrémités | 4 mm de long |
| Déplacement du bord de fuite | **+30,0 mm à y 130**, +7,0 mm à y 686 |

C'est exactement la modélisation de la variante V1P_E6 de la révision D, pour que les deux
mesures d'autorité soient comparables.

## 2. À quelle incidence le lancer, et pourquoi

**α = 9°.** Deux raisons, et la seconde est la plus utile :

1. La polaire propre du Phoenix a un point mesuré à 9°, donc C<sub>m,δ</sub> et
   C<sub>z,δ</sub> se lisent par **différence directe**, sans interpolation.
2. Avec l'autorité de la révision D (C<sub>z,δ</sub> −0,019/°), le C<sub>z</sub> attendu à
   9° braqué est d'environ **0,30** — soit précisément le C<sub>z</sub> propre à 6° (0,297).
   La traînée de trim se lit alors **à portance égale et sans interpolation** :
   C<sub>x</sub>(JE, 9°) − C<sub>x</sub>(J, 6°).

La même géométrie peut servir à d'autres incidences sans rien régénérer. Si tu as du
calcul disponible, **18°** est le second cas le plus utile : c'est là que la traînée de
trim coûte le plus.

## 3. Dépouillement

Avec α identique entre les deux calculs :

- C<sub>m,δ</sub> par degré relevé = [C<sub>m</sub>(JE) − C<sub>m</sub>(J)] / 8
- C<sub>z,δ</sub> par degré relevé = [C<sub>z</sub>(JE) − C<sub>z</sub>(J)] / 8
- **Traînée de trim** : à comparer **à portance égale, pas à incidence égale**. Chercher
  l'incidence de la polaire propre qui donne le C<sub>z</sub> de JE, puis faire
  C<sub>x</sub>(JE) − C<sub>x</sub>(propre à ce C<sub>z</sub>). À 9° cette incidence est
  6°, à 2 millièmes de C<sub>z</sub> près.

Le point de réduction des moments n'a pas d'importance ici tant qu'il est le même dans les
deux calculs : C<sub>m,δ</sub> est une **différence** à incidence égale, donc le terme de
transport C<sub>N</sub>·Δx/c s'élimine presque entièrement.

## 4. Références pour comparaison

| | Phoenix propre à 9° | attendu JE à 9° (autorité rev D) |
|---|---|---|
| C<sub>z</sub> | 0,454 | ≈ 0,30 |
| C<sub>x</sub> | 0,051 | 0,030 à 0,038 ? |
| C<sub>m</sub> au point de post-traitement (1 191,5) | −0,077 | ≈ −0,020 |

Pour mémoire, Phoenix propre à 6° : C<sub>z</sub> 0,297 et C<sub>x</sub> 0,027. Si
C<sub>x</sub>(JE, 9°) tombe entre 0,030 et 0,038, la traînée de trim à C<sub>z</sub> 0,30
vaut **4 à 15 N** à 50 m/s — à comparer aux 21,2 N de traînée externe à portance nulle.
C'est un ordre de grandeur, pas une prévision : l'elevon relevé décharge le bord de fuite
et peut modifier le tourbillon de becquet, ce qu'aucun modèle simple ne saura dire.

## 5. Contrôles

| | Phoenix | **PhoenixE** |
|---|---|---|
| triangles | 57 476 | 61 000 |
| étanche / composantes / régions de vide | oui / 1 / 1 | **oui / 1 / 1** |
| volume / surface du corps | 59,818 L / 36 130 cm² | 60,123 L / 36 216 cm² |
| `engine_face` x 1375 | 5 280,4 mm², Ø82,0 | **identique** |
| `jet_inlet` x 1610 | 2 123,5 mm², Ø52,0 | **identique** |
| chemins continus libres | 6 / 6 | **6 / 6** |

Les deux points de contrôle voxéliques qui échouent sont le même artefact qu'en Phoenix :
le canal sous les écopes fait 12 mm entre des parois de 2 mm et la grille à 6 mm le referme.
Les six chemins continus, testés exactement sur la triangulation, sont libres.
