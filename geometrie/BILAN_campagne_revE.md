# Campagne révision E — ce que la comparaison éjecteur / scellé établit (02/11/2026)

> **Je me suis trompé une deuxième fois sur cette question, et plus gravement.** J'avais
> annoncé +22 N pour l'étanchéité, puis +1 à +3 N après le relevé des pressions de V2A. La
> mesure donne **−45,6 N**. Ce document explique pourquoi, et ce que la campagne établit
> réellement.

## 1. Les mesures

| 0°, 50 m/s | V1P | V2A | **rev E éjecteur** | rev E scellé |
|---|---|---|---|---|
| Moteur | P100-RX | P100-RX | K-142G4 | K-142G4 |
| Effort net | −34,48 N | −30,24 N | **−61,47 N** | −19,09 N |
| Poussée installée | 61,87 | 62,67 | **86,94** | 41,33 |
| Installée / brute | 60 % | 61 % | **63 %** | 30 % |
| Traînée externe | 27,39 | 32,43 | **25,47** | 22,25 |
| Traînée interne | 30,96 | 31,97 | 37,26 | 78,58 |
| Débit secondaire | 0,301 | 0,133 | 0,259 | 0,000 |
| DC60 | 0,223 | 0,231 | **0,421** | 0,387 |

## 2. Le scellé n'a pas testé ce que je croyais

Ma variante scellée ferme l'annulaire mais **garde le tube de mélange Ø112 et sa sortie
Ø88**. Sans air secondaire, le seul jet — 0,329 kg/s à 1 023 K — doit remplir 6 082 mm² de
section de sortie. La continuité impose alors **157 m/s au lieu de 416**, et la poussée
brute tombe de 137 à 52 N. C'est exactement ce qui est mesuré, et c'est aussi ce que
décrit le diagnostic fourni avec les résultats : le jet Ø52 débouche brutalement dans un
Ø108, −11,3 kPa sur un culot annulaire de 70 cm² font 79 N — à comparer aux 81 N relevés.

**Ce n'est donc pas un verdict sur l'architecture, c'est un défaut de ma géométrie.**
Sceller l'annulaire sans re-coter la sortie revient à transformer le tube de mélange en
cul-de-sac à détente brusque.

## 3. Le modèle 1D avait la réponse, je ne l'ai pas appliqué

Modèle de sortie : mélange du jet et du secondaire, détente à la pression ambiante,
continuité sur la section de sortie. Confronté aux quatre cas, **sans aucun recalage** :

| | débit total | T mélange | V sortie | net calculé | **net mesuré** | écart |
|---|---|---|---|---|---|---|
| V1P, Ø88 | 0,536 | 597 K | 149 m/s | 53,2 N | 61,9 N | −8,7 |
| V2A, Ø68 | 0,368 | 738 K | 212 m/s | 59,7 N | 62,7 N | −3,0 |
| rev E éjecteur, Ø88 | 0,588 | 699 K | 192 m/s | 83,3 N | 86,9 N | −3,6 |
| **rev E scellé, Ø88** | 0,329 | 1 023 K | **157 m/s** | **35,2 N** | **41,3 N** | −6,1 |

Le modèle est biaisé bas de 3 à 9 N et ne s'est jamais trompé de signe — **y compris sur
l'effondrement du scellé, qu'il annonçait**. La variable qui commande tout est la
**section de sortie rapportée au débit qui la traverse**. L'éjecteur ne « gagne » pas :
il fournit la masse nécessaire pour qu'une sortie Ø88 ait un sens.

## 4. La vraie alternative : une tuyère adaptée au seul jet

Si l'on retire le secondaire, il faut retirer la section avec. Prévision du modèle,
circuit de refroidissement séparé à 0,10 kg/s déduit :

| sortie intérieure | V sortie | net calculé |
|---|---|---|
| Ø52 | 449 m/s | 123,5 N |
| **Ø53 (retenu)** | **433 m/s** | **118 N** |
| Ø56 | 387 m/s | 103,1 N |
| Ø60 | 337 m/s | 86,7 N — **égalité avec l'éjecteur** |
| Ø68 | 263 m/s | 62,1 N |
| Ø88 (le scellé mesuré) | 157 m/s | 27,2 N |

Tout ce qui est plus serré que Ø60 bat l'éjecteur. En retranchant le biais du modèle,
**Ø53 donne 110 à 118 N installés contre 87 mesurés**, soit un effort net de −85 à −93 N
au lieu de −61,5.

| | éjecteur mesuré | tuyère directe prévue |
|---|---|---|
| Vitesse max en palier | 295 km/h | **350 km/h** |
| T/W (10,075 kg) | 0,88 | **1,13** |
| Montée à 50 m/s | 31 m/s | 44 m/s |

**Réserve** : 350 km/h dépasse la Vne structurale de 300 km/h. L'éjecteur, lui, s'arrête
pile à 295 — l'appareil est auto-limité, ce qui est une propriété de sécurité à ne pas
jeter sans y penser. **Réserve principale** : le refroidissement. Le scellé n'a laissé
passer que 0,038 kg/s dans la baie. Avec la tuyère fine, l'annulaire de culot passe de 33
à **71 cm²**, ce qui devrait débloquer le débit, mais c'est le résultat à surveiller en
premier, avant la poussée.

## 5. Rev E contre rev D : le gain vient du moteur, sauf pour la traînée externe

Le rendement d'installation passe de 60-61 % à 63 % : la lecture « le gros de l'avance
vient de la turbine » est juste. Un point mérite pourtant d'être retenu à part :
**la traînée externe baisse de 27,39 à 25,47 N**, soit un Cx de 0,0189 contre 0,0204 —
7 % de mieux — alors même que la poupe a été élargie pour le tube V2B et que deux joues
d'entrée d'air ont été ajoutées. La forme externe de la révision E est donc un gain net,
indépendamment du moteur.

## 6. DC60 à 0,42 : la lèvre

Le DC60 double sur les **deux** variantes rev E, donc le défaut est dans l'admission, pas
dans l'échappement. Deux écarts par rapport à l'entrée de la révision D qui donnait 0,22 :

1. **La lèvre n'a aucun rayon.** Je l'ai obtenue en coupant le capot *et* l'alésage par le
   même plan : l'arête est à épaisseur nulle. La révision D avait une lèvre de 3 mm
   d'épaisseur. À un rapport de débit de 0,84 le point d'arrêt se place en avant de la
   lèvre et l'écoulement doit contourner une arête vive pour entrer — bulbe de décollement
   sur la paroi interne, juste en amont du conduit.
2. **La flèche inverse de 28°** sans bosse de compression pour pré-orienter l'écoulement.
   Sur une DSI réelle c'est la bosse qui rend la flèche acceptable ; je l'avais retirée.

Le rapport de débit n'est pas en cause : 0,84 contre 0,59 en révision D, et un rapport plus
élevé est normalement **favorable** à la distorsion.

**Correction appliquée** : bec de lèvre de 10 mm avec cloche interne qui s'ouvre de 3 mm
(lèvre elliptique, paroi ramenée à 1 mm au bord), et flèche ramenée de 28° à 12°.

## 7. Les deux géométries à calculer

| | ce qu'elle isole |
|---|---|
| `jet_revF_CFD_regions_ejecteur` | éjecteur inchangé + **lèvre profilée** → effet de la lèvre seule sur le DC60 |
| `jet_revF_CFD_regions_directe` | **tuyère directe Ø53** + lèvre profilée → effet de l'architecture d'échappement |

Comparée à l'éjecteur rev E déjà calculé, la première donne le DC60 ; comparée à la
première, la seconde donne la poussée. Si le DC60 ne redescend pas sous 0,30 avec la lèvre
profilée, la flèche passe à 0° et la bosse de compression revient.
