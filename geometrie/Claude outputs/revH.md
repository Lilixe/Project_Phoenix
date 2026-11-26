# Révision H — ce que le relevé de pression totale impose (05/11/2026)

## 1. Le relevé tranche, et il me donne tort sur la lèvre

| x | 700 | 790 | 900 | 1000 | 1100 | 1160 | **1250** | 1370 |
|---|---|---|---|---|---|---|---|---|
| pression totale (fraction de q) | 0,955 | 0,936 | 0,896 | 0,862 | 0,822 | 0,796 | **0,489** | 0,496 |
| transverse / axiale | 0,06 | 0,10 | 0,24 | 0,33 | 0,42 | 0,44 | 0,18 | 0,12 |

Les trois signatures que j'avais données se lisent directement :

- **Lèvre** : pas de pic entre 790 et 900, 4,5 % de q perdus à la bouche. La lèvre et le
  diverter font leur travail. **Mon hypothèse de lèvre à arête vive était fausse** — c'est
  la troisième fois que je me trompe sur une sous-question de cette campagne. Ce qui a
  fonctionné, c'est la grille de lecture, pas mon pari.
- **Coude** : perte régulière, transverse jusqu'à 0,44. Signature confirmée, 0,16 q au
  total — réelle mais secondaire.
- **Fusion en Y** : **0,31 q perdus sur 90 mm**, deux fois tout le conduit amont. C'est là
  qu'est le problème, et c'est bien ce que dit ton dépouillement.

## 2. Pourquoi ma fusion est mauvaise, et ce qu'elle devient

| | révision D (DC60 0,22) | révision G (DC60 0,49) | **révision H** |
|---|---|---|---|
| Pente des branches à l'arrivée | 9° | **23°** | **3,4°** |
| Forme de la jonction | cylindre Ø72 coiffant les branches | idem Ø82 | ellipse 116 × 58 → cercle Ø82 |
| Variation d'aire à la jonction | +8 % | 0 % mais marche brutale | **0 %, progressive** |
| Longueur de fusion | 20 mm de recouvrement | 30 mm | **90 mm** |
| Tranquillisation avant face compresseur | 155 mm | 175 mm | 75 mm |

Ma jonction était un élargissement brusque : deux tuyaux Ø58 encore à 18 mm de l'axe et
inclinés à 23° débouchant dans un cylindre Ø82. En révision H les branches arrivent
**parallèles** (3,4° sur les 50 derniers mm) et se touchent à y ±29 ; la section passe
ensuite d'une **ellipse 116 × 58 à un cercle Ø82 à aire rigoureusement constante**
(5 284 → 5 281 mm²) sur 90 mm.

Le virage est avancé pour permettre cette arrivée parallèle : pente maximale 16 % au
milieu du conduit au lieu d'être repoussée à la jonction.

**Contrepartie assumée** : la tranquillisation tombe de 175 à 75 mm. Si le DC60 ne descend
pas, c'est la première chose à regarder, et la seule réponse sera de reculer la face
compresseur — donc le moteur.

## 3. Tes quatre observations

**L'entrée revient contre le fuselage.** Tu as raison, et le relevé te donne raison : la
lèvre et le diverter ne coûtent que 4,5 % de q, donc le diverter ne gagne pas sa place.
Le jeu passe de 13,6 à **6 mm à la lèvre** et la bouche se plaque dès x 700. Cela raccourcit
le décalage du conduit en S, qui est précisément ce qui faisait monter la giration de
2,2/14,7° à 4,5/21,2°.

**L'aile passe maintenant au-dessus de l'entrée.** La bouche descend de z −40 à **z −56** et
s'élargit (56 × 64 au lieu de 50 × 72, aire inchangée à 3 337 mm²). Le haut du capot est à
z −20,8, l'extrados d'emplanture à z −10 : l'aile passe au-dessus, comme sur le F-22.
Aller plus loin — intrados de l'aile au-dessus du capot — demanderait de **remonter l'aile
d'environ 65 mm**, ce qui n'est pas un détail : cela déplace le CG en hauteur, change le
Cl<sub>β</sub> et donc tous les modes latéraux qu'on vient de régler, et modifie la garde
au sol et les jambes de train. C'est une décision de révision suivante, pas une retouche.

**Les bouts qui dépassent à la queue, c'est un bug à moi.** Les trois pattes de suspension
du tube s'arrêtaient à la demi-largeur du fuselage, valeur que j'appliquais aux trois
positions angulaires. Or la section n'est pas ronde : à 90° la peau est à z 78 et non à
y 96, donc la patte du haut ressortait de 18 mm. Elles sont maintenant bornées par le
**rayon de peau réel dans leur direction**, moins 1,5 mm.

**Les écopes d'ouïe sont retirées.** Elles n'ont rapporté que 151 Pa sur le plénum avant,
soit 3 N, alors que l'air aspiré par le culot était multiplié par 13 et la surface de peau
chaude par trois. Bilan net défavorable.

## 4. Pourquoi les écopes n'ont pas marché, et ce que ça implique

Ton interprétation est la bonne, et la preuve est dans ton propre tableau : **le débit
secondaire n'a pas bougé** (0,259 → 0,256 kg/s) alors que la qualité d'entrée changeait du
tout au tout. Le débit est donc fixé par l'entraînement de l'éjecteur, pas par les ouïes.
La pression de baie ne peut alors gagner que la perte de circuit économisée **à ce
débit-là** : 0,256 kg/s à travers 14 735 mm² font 14,2 m/s, soit une pression dynamique de
**123 Pa**. Il n'y a jamais eu 766 Pa à gagner — mon chiffre confondait un déficit de
récupération avec une perte de charge.

**Conséquence** : la dépression de baie, et les 22 N qu'elle met sur la cloison avant, ne
sont pas attaquables par l'admission de baie. Le seul levier restant est l'architecture
d'échappement — c'est-à-dire la **tuyère directe**, qui supprime l'entraînement et donc
l'aspiration. Les écopes y retrouveront un rôle, puisque l'annulaire de culot y devient le
débouché principal, avec 72 cm² au lieu de 33.

## 5. Contrôles de la géométrie livrée

| | valeur |
|---|---|
| triangles | 50 752 |
| étanche / composantes / régions de vide | oui / 1 / 1 |
| volume / surface | 62,648 L / 38 434 cm² |
| `engine_face` x 1375 | 227 facettes planes, 5 280,4 mm², Ø82,0 |
| `jet_inlet` x 1610 | 227 facettes planes, 2 123,5 mm², Ø52,0 |
| bouches x 700 | 3 161 mm²/côté, rapport de débit 0,83 |
| pattes de tube | r 50 → 78,1 mm à 90°, → 84,3 à 210 et 330° |

Nouvelles surfaces de mesure : `fusion_x1210`, `fusion_x1255`, `fusion_x1300`,
`fusion_x1340` — les quatre plans qui encadrent la fusion, toutes à 5 281 mm², pour lire
directement la perte de pression totale sur la seule jonction.

Fichiers : `geometrie\jet_revH_CFD\`.

## 6. Ce qu'on attend du calcul, et ce qui l'infirmerait

| grandeur | rev G | attendu rev H | si ce n'est pas le cas |
|---|---|---|---|
| p<sub>t</sub> à x 1370 | 0,496 q | **0,72 à 0,78 q** | la fusion n'était pas la cause, ou 75 mm de tranquillisation sont insuffisants |
| DC60 | 0,492 | **0,25 à 0,32** | idem |
| giration moyenne / max | 4,5° / 21,2° | 3 à 4° / 15 à 18° | le virage avancé ne suffit pas, il faut rallonger le conduit |
| air aspiré au culot | 0,026 kg/s | retour vers 0,002 | les écopes n'étaient pas en cause |
| peau > 60 °C | 23 cm² | retour vers 8 cm² | idem |
| effort net | −60,2 N | −60 à −62 N | une surprise, dans un sens ou dans l'autre |

L'effort net ne doit **pas** bouger : rien dans cette révision n'attaque l'éjecteur. Le
seul levier restant sur la poussée et sur les 22 N de la cloison avant est la **tuyère
directe**, dont la géométrie attend depuis `jet_revF_CFD_directe`.
