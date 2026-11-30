# Phoenix — modèle CFD livré (05/11/2026)

Dossier `geometrie\jet_Phoenix_CFD\`. Géométrie figée, prête au calcul.

| fichier | rôle |
|---|---|
| `jet_Phoenix_CFD_regions_directe_marque.stl` | corps, zones marquées : `corps`, `engine_face`, `jet_inlet` |
| `jet_Phoenix_CFD_ouvertures.stl` | 21 surfaces de mesure nommées |
| `CL_ecoulement_interne_Phoenix.json` | fiche de conditions limites + six cas de calcul proposés |
| `jet_Phoenix_CFD_regions_step.zip` | STEP du corps |
| `VERIFICATION_Phoenix.txt` | sortie brute des contrôles |

## 1. Ce qui change par rapport à la révision H calculée

| | rev H (mesurée, −64,4 N) | **Phoenix** |
|---|---|---|
| Axe de conduit à la lèvre | y 135 | **y 101** |
| Jeu bord intérieur d'alésage / peau | +36 à +45 mm | **−4 à −24 mm** (dans la peau) |
| Saillie du capot | 72 mm | **39 mm** |
| Bouche : section géométrique / ouverte | 3 163 / 3 163 mm² | 3 409 / **3 130 mm²** |
| Rapport de débit à 50 m/s | 0,83 | 0,84 |
| Déport latéral du conduit | 106 mm | **75 mm** |
| Pente maximale du coude | 15,9° | **11,3°** |
| Aile : z d'emplanture / anhédral | −57 / 4,0° | **−20 / 6,0°** |
| Écopes d'ouïe | aucune | **hottes de 14 mm**, 22,6 cm² de bouche |
| Tuyère | éjecteur Ø88 | **directe Ø52 → Ø53** |
| Annulaire de culot | 33,1 cm² | **72,6 cm²** |

Le disque `jet_inlet` est **identique à celui des révisions H et I** : Ø52 à x 1610,
2 123,5 mm², 416,3 m/s, 947,8 K statiques, ρ 0,3725, Mach 0,69, poussée brute 137,1 N.
Les trois calculs restent soustractibles.

## 2. Trois défauts trouvés pendant la génération

**L'entrée était bien plus détachée que je ne l'avais dit.** J'avais annoncé un diverter
de 6 mm en révision H. Ces 6 mm sont l'écart à mi-hauteur de bouche ; mais la bouche est
placée bas sur le flanc (z −56), là où la section s'est déjà refermée, et le bord
intérieur du capot passait en réalité à **43 mm** de la peau. En Phoenix l'alésage
entre dans la peau de 4 mm à la lèvre et de 24 mm à x 840.

**Les deux dérives ventrales se sont retrouvées flottantes.** Leur pied était une corde à
z constant posée à y 70. Or la peau remonte vite vers l'arrière à cette distance de l'axe :
elle est à z −46 à x 1720 mais à z −5 à x 1900, et à x 1960 le fuselage n'atteint même plus
y 70. Le pied ne touchait donc le fuselage qu'en avant de x 1813 — et uniquement **par
l'aile**, qui passait juste en dessous. L'aile remontée de 37 mm a supprimé ce pont et le
contrôle a sorti **3 composantes connexes**. Les dérives sont ramenées à y 40, où la peau
reste sous z −47 sur toute la corde, et leur pied est posé à z −42, donc dans le fuselage
d'un bout à l'autre.

**Les ouïes dorsales n'étaient ouvertes qu'à moitié, et ce depuis la révision E.** Le
découpeur de fente était un pavé à z constant, borné par la hauteur de l'**échine** (y = 0).
La peau descend vite quand on s'éloigne de l'axe — à x 1440 elle est à z 82 pour y 36 mais
à z 59 pour y 70 — si bien que le pavé ne traversait la peau que près du bord intérieur de
la fente. Les aires de fente déclarées dans toutes les fiches précédentes étaient donc
surestimées, ce qui **recoupe directement ton observation** que les surfaces `vent_*`
surestiment le débit. Le découpeur suit maintenant la peau à chaque y, et les trois fentes
sont ouvertes sur toute leur emprise déclarée.

## 3. Pourquoi 6° d'anhédral et pas 4°

L'aile monte de 37 mm à l'emplanture et de 12 mm au saumon. Passer de mi-hauteur à une
aile d'épaule ajoute du dièdre effectif par interférence aile-fuselage ; sans compensation,
le roulis hollandais redeviendrait un balancement d'aile.

| treillis, inerties rev E, 130 km/h | Cl<sub>β</sub> | ζ | 1/2 ampl. | \|φ/β\| | spiral |
|---|---|---|---|---|---|
| rev H (z −57, anhédral 4,0°) | −0,0114 | 0,115 | 0,73 s | 0,31 | 22 s |
| Phoenix à anhédral 4,0° | −0,0314 | 0,094 | 0,88 s | **0,80** | 42 s |
| **Phoenix à anhédral 6,0°** | **−0,0144** | **0,108** | **0,77 s** | **0,37** | 29 s |

Critère ζ ≥ 0,08. Le terme d'interférence retenu (+1,5° de dièdre équivalent) est une
**estimation**, pas un calcul : c'est le cas à β 8° qui le tranchera. Bénéfice annexe, les
saumons remontent de 12 mm — en révision H ils descendaient 23 mm sous le ventre.

## 4. Écopes légères

Hottes de **14 mm** au lieu des 26 mm de la révision G, dos à 9°, parois 2 mm, une par
ouïe. Bouches : 672 mm² (dorsale droite), 672 (dorsale gauche), 912 (ventrale), soit
**22,6 cm²** de prise surélevée, en plus de la partie de fente restée affleurante.

Leur logique a changé. Sous éjecteur, le débit de baie était imposé par l'entraînement
(0,259 / 0,256 / 0,263 kg/s pour trois qualités d'entrée très différentes) et les hottes de
26 mm coûtaient plus qu'elles ne rapportaient : +151 Pa, mais ×13 d'air avalé au culot et
×3 de peau chaude. Sans éjecteur, le débit n'est plus mû que par l'écart de pression
ouïes-culot, et la récupération d'entrée redevient le levier — d'où une hotte, mais petite.

## 5. Contrôles

| | valeur |
|---|---|
| triangles | 57 476 |
| étanche / composantes connexes / régions de vide | **oui / 1 / 1** |
| volume / surface du corps | 59,818 L / 36 130 cm² |
| `engine_face` x 1375 | 227 facettes, 5 280,4 mm², Ø82,0 |
| `jet_inlet` x 1610 | 238 facettes, 2 123,5 mm², Ø52,0 |
| points de contrôle reliés à l'amont (voxels 6 mm) | 19 sur 21 |
| chemins continus libres (test exact) | **6 sur 6** |

**Les deux points de contrôle qui échouent sont un artefact de résolution, pas un défaut.**
Le canal sous les écopes fait 12 mm de haut entre des parois de 2 mm ; la voxelisation
globale, au pas de 6 mm, le referme. Le contrôle a donc été refait autrement : 241 points
échantillonnés en continu depuis l'amont de la bouche d'écope jusqu'à l'intérieur de la
baie, testés **exactement** sur la triangulation. Aucun point dans le solide, pour les deux
écopes. Les quatre autres chemins — bouche droite et bouche gauche jusqu'à la face
compresseur, plan de jet jusqu'au culot, baie jusqu'à l'annulaire — sont libres de la même
façon. Les coupes transversales de `Phoenix_ecopes.png` montrent la hotte, le canal et la
fente traversante.

## 6. Cas de calcul proposés (dans la fiche)

| α | β | V | objet |
|---|---|---|---|
| 0° | 0° | 50 m/s | référence, comparable à rev H (−64,4 N) |
| 8° | 0° | 50 | distorsion en manœuvre, début de polaire |
| 14° | 0° | 50 | C<sub>z</sub> maximal attendu de la rev D à 12-14° |
| 18° | 0° | 50 | dimensionnement du becquet : le C<sub>z</sub> doit encore monter |
| 22° | 0° | 50 | dC<sub>m</sub>/dα ne doit pas devenir positif avant cette incidence |
| 8° | 8° | 50 | distorsion en dérapage **et** Cl<sub>β</sub> réel, qui tranche l'estimation d'interférence d'aile haute |

## 7. Ce qu'on attend, et ce qui l'infirmerait

**Poussée.** C'est le changement de tuyère qui porte l'enjeu : le modèle 1D, recalé sur six
cas mesurés avec un biais de −2,0 à −8,7 N toujours du même côté, donne 114 à 126 N
installés, moins environ 11 N de frottement de tube qu'il ne porte pas, soit **105 à 120 N
contre 86,2**. Effort net attendu **−85 à −100 N** si la traînée externe tient. Ce qui
pourrait le démentir : une traînée de culot de 5 à 15 N sur les 72,6 cm² ouverts.

**Distorsion.** La mise à plat fait avaler toute la couche limite de flanc (13,8 mm à
x 700), ce que faisait la révision D — qui sortait DC60 0,22. On part de 0,115, donc il y a
de la marge, mais **une remontée du DC60 vers 0,18-0,25 ne serait pas une surprise**. Si
elle dépasse 0,30, c'est le signe qu'il faut rendre quelques millimètres de diverter.

**Traînée externe.** Le capot passe de 72 à 39 mm de saillie, ce qui devrait gagner ; les
trois écopes et l'aile remontée coûtent. Je ne me risque pas à un chiffre : en révision H
j'avais déjà manqué les 3,8 N que valait la mise à plat partielle.

**Modes latéraux.** Le cas à β 8° donnera Cl<sub>β</sub> réel. Si l'interférence d'aile
haute vaut nettement plus que les +1,5° estimés, l'anhédral devra encore monter.
