# Résultats de la révision H et proposition de tuyère directe (révision I) — 05/11/2026

## 1. Ce que le calcul rev H confirme, et où je m'étais trompé

| | rev E éjecteur | rev G F-22 | **rev H** | ce que j'avais annoncé |
|---|---|---|---|---|
| C<sub>x</sub> externe | 0,0189 | 0,0185 | **0,0162** | non chiffré |
| Traînée externe | 25,5 N | 24,9 N | **21,7 N** | non chiffré |
| Poussée installée | 86,9 N | 85,1 N | 86,2 N | inchangée ✔ |
| **Effort net** | −61,5 N | −60,2 N | **−64,4 N** | −60 à −62 ✘ |
| DC60 | 0,42 | 0,49 | **0,115** | 0,25 à 0,32 ✘ (mieux) |
| p<sub>t</sub> face compresseur | — | 0,496 q | **0,618 q** | 0,72 à 0,78 ✘ |
| Giration moyenne / max | — | 4,5° / 21,2° | **3,6° / 24,2°** | 3-4° ✔ / 15-18° ✘ |
| Débit secondaire | 0,259 | 0,256 | **0,263 kg/s** | inchangé ✔ |
| Peau > 60 °C | 8,5 cm² | 23 cm² | **12 cm²** | retour vers 8 ✔ |

**L'effort net a bougé, et pas pour la raison que j'attendais.** J'avais dit qu'il ne
devait pas bouger puisque rien n'attaquait l'éjecteur. C'est vrai côté poussée : 86,2 N
installés contre 86,9 en rev E, soit 0,7 N d'écart sur une grandeur de 87. Les 2,9 N de
gain net viennent **entièrement de la traînée externe**, que je n'avais pas chiffrée :
plaquer l'entrée et retirer les écopes valent 3,8 N, soit 15 % de la traînée externe. Je
l'avais présenté comme un effet sur le conduit, pas comme un gain de traînée.

**Le DC60 est meilleur que ce que j'osais prévoir, et la récupération est moins bonne.**
Les deux se sont donc découplés, ce que je n'avais pas anticipé : j'avais supposé que
récupérer la pression perdue à la fusion suffirait à uniformiser. En réalité l'ancienne
jonction en Y **redistribuait** plus qu'elle ne détruisait. La fusion à aire constante
transforme une perte concentrée et asymétrique en une perte étalée et symétrique : le
DC60 tombe de 0,49 à 0,115 pendant que la récupération ne gagne que 0,12 q sur les 0,25
attendus.

**Et il faut remettre la récupération à l'échelle.** 946 Pa de pression totale pour 1 531
Pa de pression dynamique font 0,618 q, ce qui sonne mal. Mais le critère moteur porte sur
le **rapport de pressions totales**, et il vaut (101 325 + 946) / (101 325 + 1 531) =
**0,9943**. Le critère du dossier rev E était ≥ 0,97 avec DC60 ≤ 0,40.

> **Le point 2 du dossier de la révision E est tenu à 0° d'incidence : 0,9943 et 0,115
> contre 0,97 et 0,40 demandés.** Restent les cas α 8°, α 14° et α 8° / β 8°.

**La giration de pointe est le seul indicateur qui se dégrade** (24,2° contre 21,2°) alors
que la moyenne baisse. L'explication la plus probable est géométrique : les deux
tourbillons de Dean, un par coude, arrivaient séparés par la marche de l'ancienne
jonction ; ils se rencontrent maintenant de front sur l'axe, dans la couture de la fusion.
Je ne propose pas d'y toucher. Le compresseur du K-142G4 est centrifuge, donc tolérant à
la giration, et le critère industriel — le DC60 — est à 0,115. Si on voulait l'attaquer, ce
serait un séparateur mince sur l'axe dans les 90 mm de fusion, à peser contre sa propre
traînée et son risque de sillage.

**Sur les plans de fusion, tu as raison d'être prudent.** Un flux relevé à 0,35-0,38 kg/s
pour 0,322 réels, c'est 9 à 18 % de trop, et une moyenne pondérée par ce flux est fausse
d'autant. En revanche la **différence** entre les quatre plans reste exploitable : le biais
est commun aux quatre, donc 0,86 → 0,80 q se lit comme une perte de 0,06 q sur la fusion,
contre 0,31 q en rev G. C'est cohérent avec le DC60, et c'est la seule lecture que je
retiens de ces plans. La valeur qui compte — 946 Pa à `engine_face` — est sur un plan dont
j'ai vérifié l'aire à 5 280,4 mm².

## 2. Une conséquence de construction : 347 °C sur la peau

12 cm² au-dessus de 60 °C, c'est peu, mais le pic de **347 °C au bord de fuite (x 1999)**
est une contrainte de matériau, pas un détail de CFD. Verre-époxy tient 120 °C, carbone-
époxy 150. Les 30 derniers millimètres de la poupe et la lèvre de tuyère doivent être
**métalliques ou céramiques** — inox fin ou une bague usinée. À porter au dossier de
construction ; la révision I ne l'améliorera pas, elle l'aggravera (jet non dilué).

## 3. Le débit secondaire ne dépend pas de l'admission de baie — c'est maintenant prouvé

| | rev E éjecteur | rev G (avec écopes) | rev H (sans écopes) |
|---|---|---|---|
| Qualité d'entrée de baie | fentes affleurantes | écopes surélevées 26 mm | fentes affleurantes |
| Débit secondaire | 0,259 kg/s | 0,256 kg/s | 0,263 kg/s |

Trois qualités d'admission très différentes, **1,4 % d'écart sur le débit**. Le débit de
baie est fixé par l'entraînement de l'éjecteur, point. Les pistes 1 et 5 sont donc toutes
les deux retirées, et le seul levier qui reste sur la poussée est l'architecture
d'échappement.

## 4. Révision I — la tuyère directe, sur la géométrie de la révision H

### Pourquoi pas `jet_revF_CFD_directe`

Deux raisons, et la première est un défaut de ma géométrie.

**Le marquage des zones a révélé que le plan de jet n'existait pas dans ce modèle.** Dans
la variante directe de la révision F, le tube partait à x 1604 avec un alésage Ø57, c'est-
à-dire **en amont** du disque de jet prévu à x 1610. Le disque Ø52 se retrouvait noyé dans
le solide, et la seule face amont de la veine chaude faisait 2 545 mm² au lieu de 2 124 —
**20 % de trop**. En imposant la vitesse de jet on aurait eu 20 % de débit en trop ; en
imposant le débit, une vitesse et une quantité de mouvement fausses d'autant. Le calcul
serait parti sans erreur et aurait donné un résultat faux.

**Et la comparaison n'aurait pas été propre.** La rev F porte l'ancienne fusion en Y
(DC60 ~0,45) et l'entrée non plaquée (C<sub>x</sub> 0,0185 environ). La comparer à la
rev H mélangerait trois changements. Il faudrait aussi calculer `revF_ejecteur` comme
témoin, soit deux calculs sur une géométrie périmée au lieu d'un seul.

La révision I est donc **la révision H, strictement, avec la seule tuyère changée**. Le
témoin existe déjà et il est mesuré : −64,4 N.

### Ce qui change, et rien d'autre

| | rev H (éjecteur) | **rev I (directe)** |
|---|---|---|
| Alésage au plan de jet | Ø52 → Ø108 (tube de mélange) | **Ø52, constant** |
| Sortie | Ø88 (jet + secondaire) | **Ø53 (jet seul)** |
| Longueur de mélange | 390 mm | sans objet |
| Débouché de baie | annulaire d'échappement 33,1 cm² | **annulaire de culot 72,6 cm²** |
| Section de baie à x 1700 | 102 cm² | **176 cm²** |
| `jet_inlet` | Ø52 à x 1610, 2 123,5 mm² | **identique** |

La condition aux limites de jet est **rigoureusement la même disque pour disque** :
416,3 m/s, 947,8 K statiques, ρ 0,3725, Mach 0,69, poussée brute 137,1 N sur 2 123,5 mm²
à x 1610. C'est ce qui rend les deux calculs soustractibles.

### Prévision, et ce qui pourrait la démentir

Le modèle 1D est maintenant confronté à **six cas mesurés** et son biais est toujours du
même côté, entre −2,0 et −8,7 N (pessimiste) :

| cas | modèle | mesuré | écart |
|---|---|---|---|
| V1P Ø88 | 53,2 | 61,9 | −8,7 |
| V2A Ø68 | 59,7 | 62,7 | −3,0 |
| rev E éjecteur | 83,3 | 86,9 | −3,6 |
| rev E scellé | 35,2 | 41,3 | −6,1 |
| rev G F-22 | 82,7 | 85,1 | −2,5 |
| **rev H** | **84,2** | **86,2** | **−2,0** |

Pour la tuyère directe Ø53 il donne 114 à 126 N installés selon le débit de baie (0 à
0,15 kg/s). Il faut en retirer un terme qu'il ne porte pas : le **frottement du tube**.
390 mm de Ø52 à 433 m/s, f ≈ 0,02, pression dynamique de jet 34,9 kPa → 5,2 kPa de perte,
soit **11 N** sur 22,06 cm². D'où :

> **Poussée installée attendue 105 à 120 N** (contre 86,2), et **effort net −83 à −98 N**
> si la traînée externe tient ses 21,7 N.

Trois choses pourraient démentir cela, et il faut les regarder dans cet ordre :

1. **Le culot.** 72,6 cm² de culot ouvert alimenté par de l'air de baie lent. L'alésage
   est rempli par le jet, donc il n'y a pas la cavité à −11,3 kPa qui avait coûté 81 N à
   la variante scellée — mais une traînée de culot de 5 à 15 N est plausible et viendrait
   directement en déduction.
2. **Le refroidissement.** L'éjecteur disparaît, donc l'aspiration de baie aussi. Le débit
   de baie n'est plus mû que par l'écart de pression entre les ouïes et le culot. S'il
   s'effondre, le tube — qui porte maintenant le jet **non dilué** — rayonne dans un air
   quasi immobile et la peau monte. C'est là que **les écopes retrouvent leur rôle** : le
   calcul rev G a montré qu'elles gagnent 151 Pa, inutiles sous éjecteur mais pas quand
   c'est l'écart de pression qui fait le débit.
3. **Les 22 N de la cloison avant.** Ils viennent de la dépression de baie. Sans éjecteur
   ils devraient disparaître ; s'ils ne disparaissent pas, mon bilan de pression de baie
   est à revoir.

### Ce qui est livré

`geometrie\jet_revI_CFD_directe\` : STL du corps avec zones marquées (`corps`,
`engine_face`, `jet_inlet`), STL des surfaces de mesure, STEP, et
`CL_ecoulement_interne_revI.json`.

Les surfaces de mesure suivent la révision H, avec trois changements imposés par
l'architecture : `veine_x1700` / `veine_x1900` / `sortie_tuyau` passent à la section du
nouvel alésage (21,6 / 22,0 / 22,1 cm² au lieu de 91,6 / 76,4 / 62,0),
`annulaire_secondaire` disparaît — il n'y a plus d'éjecteur à alimenter — et `sortie_baie`
passe de 33,1 à 72,6 cm², ce qui est désormais la seule sortie de la baie.

## 5. Sur la révision F

`jet_revF_CFD_regions_ejecteur_marque.stl` est livré, marqué et valide (`engine_face`
Ø82,0 / 5 280,4 mm² à x 1375, `jet_inlet` Ø52,0 / 2 123,5 mm² à x 1610). Mais **je ne
recommande pas de le calculer** : son unique objet était de tester la lèvre profilée sur
le DC60, et cette question est morte deux fois — le relevé a montré que la lèvre coûtait
4,5 % de q, et la rev H sort un DC60 de 0,115 sans y toucher. C'est 2 h 30 de calcul qui
n'apprendraient rien.

`marque.py` est livré aussi : il découpe les disques de condition aux limites hors de
n'importe quel STL de la campagne (`marque.py <entrée> <sortie> [x_face] [x_jet]`). Un
triangle n'est capturé que si ses trois sommets sont à moins de 0,02 mm du plan **et** si
sa normale est axiale à moins de 1°, donc une facette de paroi qui effleure le plan n'est
jamais prise par erreur.
