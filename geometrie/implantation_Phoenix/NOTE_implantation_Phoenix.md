# Implantation interne Phoenix — bilan definitif (08/11/2026)

Architecture de caisson validee (longeron en fleche + longeron arriere + caisson central
+ F5 recule + F6). Controle voxelique au pas de 4 mm sur **51 elements :
zero interference non declaree, zero element hors enveloppe.**

| fichier | role |
|---|---|
| `ecorche_Phoenix.png` | 4 vues : profil, plan, coupe x 1375 (face moteur), coupe x 1200 |
| `implantation_Phoenix.log` | sortie brute : clash, carburant, centrage, balayage |
| `inerties_Phoenix.txt` | masses, CG et inerties des trois cas |
| `nomenclaturePhoenix.py` | les 51 elements, geometrie et masses |
| `internePhoenix.py` | voxelisation, detection de clash, CG et inerties |
| `conduitsPhoenix.py` | tables de conduits Phoenix (branche, tronc, tuyere) |

## 1. Masse, centrage, inerties

| cas | masse | CG | marge | z CG | T/W | autonomie |
|---|---|---|---|---|---|---|
| a vide | 8 794 g | 1 260,4 | 6,42 % | -14,5 | — | — |
| **selle pleine** | **10 145 g** | **1 258,9** | **6,63 %** | -10,6 | **1,13** | 3,1 min |
| selle + 50 % aile | 11 802 g | 1 243,1 | 8,82 % | — | 0,97 | 6,8 min |
| selle + aile pleine | 13 458 g | 1 231,2 | 10,48 % | -18,4 | 0,85 | 10,6 min |

Foyer CFD 1 306,6 mm, MAC 719,6 mm, BA de MAC 1 093,4 mm. CG lateral -1,5 mm.

| remplissage d'aile | masse | CG | marge | T/W | autonomie | elevon a 18° | Ixx |
|---|---|---|---|---|---|---|---|
| 0 % | 10 145 g | 1 258,9 | 6,63 % | 1,13 | 3,1 min | 7,0° | 0,2890 |
| 25 % | 10 973 g | 1 250,4 | 7,81 % | 1,04 | 5,0 min | 7,9° | 0,3304 |
| 50 % | 11 802 g | 1 243,1 | 8,82 % | 0,97 | 6,8 min | 8,7° | 0,3716 |
| 75 % | 12 630 g | 1 236,8 | 9,71 % | 0,90 | 8,7 min | 9,3° | 0,4127 |
| 100 % | 13 458 g | 1 231,2 | 10,48 % | 0,85 | 10,6 min | 9,9° | 0,4537 |

CG entre 1 231 et 1 260 mm quel que soit le remplissage, donc dans la plage utilisable
(1 220 a 1 270), toujours en avant du foyer local de la plage 12-18° (1 299 mm), et le
braquage d'equilibre a 18° ne depasse jamais 9,9°. **Aucun lest, aucun deplacement
d'equipement.**

## 2. Les deux points de vigilance

**La marge au cas le plus leger est passee de 7,96 % a 6,63 %.** La nouvelle structure
arriere (longeron arriere, F5 recule a 1 587, F6 a 1 760) a recule le CG de 10 mm. Le
plancher de 5 % retenu depuis la revision C correspond a un CG de 1 270,6 mm : **il reste
12 mm de marge de recul.** Toute masse ajoutee a l'arriere devra etre compensee.

**La selle est tombee de 1,85 a 1,67 L** : les ponts et les ames du caisson central la
traversent (-190 cm3). **1,67 L font 3,1 minutes** — les cellules d'aile ne sont pas une
option, c'est la condition pour voler plus de trois minutes.

## 3. Carburant

| | brut | utile | masse | autonomie seule |
|---|---|---|---|---|
| reservoir-selle | 1 853 cm3 | **1,67 L** (-10 %) | 1 351 g | 3,1 min |
| cellules de BA d'aile, y 118-340 | 4 648 cm3 | **4,09 L** (-12 %) | 3 313 g | 7,5 min |
| **total** | | **5,76 L** | **4 664 g** | **10,6 min** |

La reserve sur la capacite des cellules est levee : les 2,73 L de la rev E et les 4,26 L du
premier calcul differaient parce que le trace du longeron — qui est la limite arriere de la
cellule — n'etait pas fige. Avec le longeron en fleche et une emprise arretee a y 340, la
capacite est de **4,09 L**. S'arreter a 340 plutot qu'a 420 coute 1,8 min d'autonomie et
economise 56 % d'inertie de roulis ajoutee : choix fait au profit de la manoeuvrabilite.

## 4. Masse a vide : 8 794 g, soit +290 g

| poste | delta |
|---|---|
| longeron avant en fleche (140 g) au lieu du droit (120 g) | +20 g |
| longeron arriere, nouveau | +90 g |
| caisson central (4 panneaux, 210 g) au lieu de la cle O20 (95 g) | +115 g |
| cadre F6 | +55 g |
| ames de derive descendues et elargies | +20 g |
| vessies de cellules, emprise reduite a y 340 | -10 g |

## 5. Reste a traiter

1. **Train d'atterrissage** : le cas a 13,5 kg fait 1 051 N au total, soit **421 N par jambe
   principale** (atterrissage cellules pleines a 2,5 m/s). A confronter a la fiche du retract.
2. **`parametres.py`** : x_cg 1,1915 -> **1,2589** m (selle pleine), BA de MAC 1,043 ->
   **1,0934** m.
3. **Flottement** : seul poste structural non quantifie. Question de raideur en torsion du
   caisson, pas de resistance. Les cellules de BA travaillent dans le bon sens.
4. Deux consignes de pilotage issues de cette implantation : **18° d'incidence maximum** et
   **charge limite 1 000 N** (10 g cellules vides, 7,6 g pleines).
