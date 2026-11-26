# Révision G — entrée type F-22 et relecture des six pistes (03/11/2026)

## 1. L'entrée d'air type F-22

Trois caractéristiques font la signature du F-22, et la troisième est la plus utile ici.

**Bouche caret.** Parallélogramme à bords droits, pas de bouche ronde : demi-largeur 25 mm,
demi-hauteur 36 mm, exposant de forme 4, flanc extérieur en dévers de 12°. Aire frontale
**3 337 mm²**, exactement la cible du K-142G4 (rapport de débit 0,79 à 50 m/s).

Au passage, le coude se détend : rayon de courbure rapporté au diamètre **R/D = 6,4**
contre 5,6 sur l'entrée actuelle (8,2 en révision D).

**Alignement de planform.** Le plan de lèvre est doublement raké : **50° en plan**, soit la
flèche du bord d'attaque de l'aile, bord extérieur en avant ; **18° en profil**, bord bas en
avant. C'est ce double rake qui donne la forme en « caret ».

**Diverter.** C'est la vraie raison de proposer cette entrée, et pas seulement le style.

Jeu mesuré entre le flanc et la **face extérieure du capot**, paroi de 3,5 mm déduite :

| x | jeu de diverter | couche limite | rapport | saillie du capot |
|---|---|---|---|---|
| 640 (lèvre) | **13,6 mm** | 12,8 mm | **1,06** | 71 mm |
| 680 | 11,6 | 13,5 | 0,86 | 71 |
| 720 | 9,3 | 14,1 | 0,66 | 70 |
| 780 | 3,4 | 15,0 | 0,23 | 67 |
| 850 | fermé | — | — | 60 |

Le diverter couvre la couche limite au **plan de capture**, là où cela compte, puis se
referme : une fois dans le conduit il n'y a plus de couche limite de fuselage à écarter.
La saillie reste de 71 mm, soit celle de la joue actuelle — le diverter ne coûte donc
rien en encombrement.

À comparer à l'entrée actuelle, où le bord intérieur de l'alésage passe à **+0,1 mm du
flanc à la lèvre et à −7,3 mm à x 760**, capot compris : la couche limite du flanc, 13,8 mm à x 700, est
**intégralement avalée**. Sur une bouche de 67 mm, cela fait un tiers de la section remplie
d'air à faible quantité de mouvement.

La bouche descend aussi sous l'arête latérale (centre à z −40, soit −76 à −4), au lieu
d'être à hauteur d'arête. C'est le placement du F-22, et cela éloigne la bouche du
tourbillon d'arête.

**Réserve honnête** : la révision D avalait elle aussi sa couche limite — la bouche en D
était plaquée au flanc, centre à 3 mm sous la peau — et sortait pourtant un DC60 de 0,22.
L'ingestion de couche limite n'explique donc pas tout, et je ne la présente pas comme la
cause unique. Voir piste 3.

## 2. Relecture des six pistes

### Piste 1 — agrandir l'anneau : **je dois corriger la prémisse, elle vient de moi**

Les 2 910 mm² sont **la surface de mesure que j'ai placée** (anneau r 44 → 53,5 à x 1625),
pas le passage physique. Entre la fin de l'écran (r 52, x 1616) et l'entrée de tube
(x 1635), le passage réel va de r 26 à r 54, soit **7 037 mm²** — *plus large* que les
4 937 mm² de la révision D.

| | aire | vitesse à 0,259 kg/s | pression dynamique |
|---|---|---|---|
| plan de mesure (le mien) | 2 910 mm² | 74 m/s | 3 301 Pa |
| **passage réel** | **7 037 mm²** | **31 m/s** | **564 Pa** |

L'anneau n'est donc pas l'étranglement, et les 3 300 Pa sont un artefact de mon plan de
mesure. **Cette piste ne vaut pas un calcul**, et c'est ma faute si elle était en tête.
Le plan de mesure est corrigé dans le nouvel export.

### Piste 5 — alimenter la baie : **à passer en tête, c'est le plus gros levier**

Les chiffres de charge sont justes : −1 186 Pa sur une cloison avant de 18 900 mm² font
bien **22,4 N**. Mais le débit n'est pas limité par l'aire : 0,259 kg/s à travers
14 735 mm² efficaces font seulement 14 m/s. Ce qui manque, c'est la **récupération de
pression totale à l'entrée des ouïes**.

| x | couche limite |
|---|---|
| 1 400 | 24,0 mm |
| 1 475 | 25,0 mm |
| 1 550 | 26,1 mm |

Une fente affleurante est **entièrement noyée** dans cette couche limite : elle récupère
0,3 à 0,5 q. Une écope dont la bouche sort au-dessus en récupère 0,9 à 1,0. L'écart,
0,5 q = 766 Pa, appliqué à la cloison avant, vaut **14,5 N** — et jusqu'à 18 N si la
récupération est meilleure. C'est plus que tout le reste de la liste réuni.

La révision D avait déjà tranché ce point : la variante V3E remplaçait les fentes par des
écopes surélevées. **Le nouveau modèle les reprend** : hotte de 26 mm de hauteur (la couche
limite en fait 25), dos à 9°, parois de 2 mm, une par ouïe.

Leur déséquilibre — 0,177 kg/s en ventrale contre 0,073 pour les deux dorsales — se
comprend d'ailleurs par là : la ventrale est plus large et moins noyée.

### Piste 2 — balayer la sortie : d'accord, mais après la piste 5

À débit secondaire figé à 0,259 kg/s, le modèle donne :

| sortie | V sortie | net |
|---|---|---|
| Ø76 | 257 m/s | 121,7 N |
| Ø80 | 232 m/s | 107,0 N |
| Ø84 | 210 m/s | 94,3 N |
| **Ø88 (actuel)** | 192 m/s | 83,3 N |
| Ø92 | 175 m/s | 73,7 N |

Le débit n'est évidemment pas figé : V2A a montré qu'un orifice plus serré étouffe
l'aspiration, et c'est précisément pourquoi l'optimum ne peut sortir que du calcul. Mais
la pente est raide — 14 N pour 4 mm — donc le balayage vaut le coup. Il dépend du débit
secondaire, donc il doit venir **après** la piste 5, pas avant.

### Piste 3 — lire le champ avant de toucher : d'accord, et voici quoi y chercher

Trois causes candidates, qui laissent trois signatures différentes sur la carte de pression
totale entre x 900 et 1340 :

| cause | signature |
|---|---|
| couche limite avalée | déficit sur le côté **intérieur** du conduit, présent dès x 790 et qui ne se résorbe pas |
| coude trop serré | **paire de cellules contrarotatives**, déficit au flanc intérieur du coude, qui **croît** avec x |
| décollement de lèvre | déficit **extérieur ou haut**, maximal vers x 790-900 et qui **décroît** ensuite |

Je rajoute un candidat chiffré que la liste n'avait pas : **le coude est plus serré qu'en
révision D**. Rayon de courbure moyen rapporté au diamètre : **R/D = 5,6** contre **8,2**
en révision D. L'écoulement secondaire d'un coude varie comme D/R : le mien est 1,5 fois
plus chargé. C'est une cause indépendante de la lèvre et du diverter, et elle se lit à la
signature ci-dessus.

Et l'incidence : à 0° on ne sait effectivement rien. Un cas à 8° et un cas à 8° de dérapage
coûtent deux calculs mais ferment la question de fiabilité.

### Piste 4 — longueur de mélange : d'accord, incertain

420 °C en moyenne et 595 °C au maximum à x 1980 veulent dire que le mélange n'est pas
terminé. Une conséquence utile : **le modèle 1D suppose un mélange complet, il est donc
optimiste** — ce qui est cohérent avec son biais mesuré de −3 à −9 N.

### Piste 6 — traînée externe en dernier : d'accord sans réserve

C<sub>x</sub> 0,0189 est le meilleur de toutes les géométries ventilées comparées, et le
scellé ne gagne que 3 N avec des ouïes quasi inactives. Le gisement est effectivement
limité.

## 3. Ordre proposé

1. **Écopes d'ouïe** (piste 5) — +14 à +18 N attendus, et c'est dans le modèle livré.
2. **Champ de pression totale** (piste 3) — ne coûte rien de plus que le dépouillement du
   même calcul, et tranche entre trois causes de DC60.
3. **Balayage de la sortie** (piste 2) — une fois le débit secondaire stabilisé.
4. Incidence et dérapage.
5. Longueur de mélange (piste 4).
6. ~~Anneau d'éjecteur~~ (piste 1) — retirée, la prémisse était un artefact de mesure.
