# SYNTHÈSE PROJET — révision J, état final

**Ce document rassemble tous les chiffres finaux du projet**, discipline par discipline, dans
la notation de l'annexe. Il est fait pour être lu **avec** l'*Annexe — lexique, formules,
unités et conventions* ouverte à côté : chaque section renvoie au paragraphe de l'annexe qui
donne la définition, la formule et l'unité des grandeurs qu'elle utilise. Le lecteur qui ne
connaît pas le domaine lit l'annexe §1 (« les dix idées »), puis revient ici.

**Notation.** Comme dans l'annexe, les indices sont écrits à la suite, sans typographie
particulière : `Cz` se lit « C indice z », `Clβ` « C indice l bêta », `xcg` « x indice cg ».

**Statut de ce document.** Il ne contient que des valeurs **arrêtées**. Les chiffres
intermédiaires, les pistes abandonnées et les erreurs corrigées en route sont dans les
documents de campagne, qui gardent leur valeur de journal. En cas de contradiction avec un
document antérieur, c'est celui-ci et la *Référence rev J — synthèse définitive* qui font foi.
**L'annexe a été alignée sur ces valeurs le 30/11** ; le §18 dit sur quoi.

Configuration décrite : **révision J — tuyère directe, drapage mixte, garnissage thermique de
baie arrière, anneau d'inox de lèvre, gyro de lacet.**

---

## 1. Carte d'identité — les quinze chiffres à retenir

| | valeur | → annexe |
|---|---|---|
| longueur / envergure / hauteur | **1 998 / 1 400 / 485 mm** | §3.1 |
| surface de référence `S` | **0,878 m²** | §5 |
| allongement `A` | **2,23** | §3.1 |
| corde de référence `c` (MAC) | **0,7196 m** | §5 |
| turbine | **KingTech K-142G4**, 140 N nominal | §3.5 |
| masse selle pleine / cellules pleines | **9 914 / 13 227 g** | §15 |
| centre de gravité `xcg` selle pleine | **1 256,4 mm** | §3.4 |
| foyer `xF` | **1 306,6 mm** | §8 |
| marge statique `SM` | **6,97 % de MAC** | §8 |
| poussée installée à 50 / 104 m/s | **111,3 / 79,5 N** | §10 |
| vitesse maximale `Vmax` | **103 m/s · 371 km/h** | §9 |
| décrochage équilibré `Vs` | **57 / 63 / 69 km/h** | §9 |
| virage soutenu à 130 km/h | **4,01 g, rayon 34 m** | §9 |
| amortissement du roulis hollandais `ζ` | **0,081 à 0,110** (critère 0,08) | §14 |
| vitesse de flottement | **491 m/s, soit 4,8 × `Vmax`** | §13 |

**État : forme externe gelée, tous les postes de calcul fermés.** Il ne reste aucun calcul
capable de forcer une refonte.

---

## 2. Les trois conventions sans lesquelles tout se lit faux

→ **annexe §2** pour les conventions complètes, **§7** pour le transport.

**2.1 Le repère.** `x` de la pointe vers la tuyère, 0 à 2 000 mm ; `y` vers la droite,
±700 mm ; `z` vers le haut, **zéro sur l'axe de la turbine**. Toutes les cotes du dossier s'y
rapportent. Ce n'est pas le repère de la mécanique du vol classique, mais les coefficients de
moment restent donnés dans les conventions usuelles du vol.

**2.2 Le point de réduction.** Le calcul CFD donne les moments à **`xref` = 1 191,5 mm**,
hérité de la révision D. Le centre de gravité réel est à **1 256,4 mm**. Tout `Cm` brut doit
donc être transporté :

> `Cm(xcg) = Cm(xref) + CN · (xcg − xref) / c` = `Cm(1191,5) + 0,0902 · CN`

L'écart entre les deux points vaut **9,02 % de MAC de marge statique** : c'est plus que la
marge elle-même. Deux pièges s'y rattachent, tous deux rencontrés en vrai : **`Cmδ` n'est pas
invariant** (il passe de +0,0104 à +0,0084 par degré entre les deux points, soit 20 %), et
**`Clβ` doit être transporté en `z`**, le CG étant 10,6 mm sous l'axe de calcul.

**2.3 Le signe de l'effort net.**

> **effort net = traînée − poussée installée**, positif vers l'arrière

Négatif, il reste de la poussée ; nul, c'est la définition de `Vmax` ; positif, l'avion
décélère. **Les +1,9 N relevés à 104 m/s sont donc un excédent de traînée** : 104 m/s est
au-dessus de la vitesse maximale, qui vaut 103 m/s. La lecture inverse de ce signe avait fait
annoncer 105 m/s pendant trois jours.

---

## 3. Géométrie — gelée

→ **annexe §3.1** pour le vocabulaire des formes, **§5** pour les grandeurs de référence.

| | valeur |
|---|---|
| longueur hors tout | **1 998 mm** |
| envergure `b` | **1 400 mm** (y ±700) |
| hauteur hors tout | **485 mm** *(mesurée sur le modèle)* |
| surface de référence `S` | **0,878 m² = 87,8 dm²** |
| allongement `A = b²/S` | **2,23** |
| corde aérodynamique moyenne `c` | **719,6 mm**, bord d'attaque de MAC à **1 093,4 mm** |
| volume de l'enveloppe | **59,82 L** |

**Aile delta.** Flèche de bord d'attaque `Λ` **50°**, corde d'emplanture à l'axe 1 044 mm,
corde de saumon 210 mm (effilement `λ` = 0,20), bord de fuite à x 1 813. Profil NACA à **9 %
d'épaisseur**, dégressif sous y 180. **Anhédral `Γ` 6°**, emplanture à z −20. Becquet (LERX)
d'apex à x 480, jonction au bord d'attaque à y 180 — c'est lui qui fait qu'il n'y a **aucun
`Cz` maximal avant 21°**. Elevons à la charnière **78 % de corde**, de y 130 à 686, en deux
segments par demi-aile, donc quatre servos.

**Double dérive.** 15 dm² au total, inclinaison 20°, hauteur 360 mm, corde 302 au pied et 115
au saumon, flèche 45°, pied à x 1 480, y ±90. **Gouvernails nécessaires** : c'est par eux
qu'agit le gyro de lacet (§10).

**Entrée caret plaquée.** Lèvre à x 648, flèche en plan 50°, flèche de profil 18°, bouche
**3 409 mm² géométriques / 3 130 mm² réellement ouverts** par côté. Le bord intérieur de
l'alésage entre dans la peau (−4 mm à la lèvre, −24 mm à x 840) ; saillie de capot 39 mm.
Déport latéral du conduit 75 mm, pente maximale du coude 11,3°.

**Tuyère directe.** Ø52 au plan de jet (x 1 610) → Ø53 au culot (x 2 000), longueur 390 mm,
annulaire de culot **72,6 cm²**.

**Ouïes de baie.** Trois fentes affleurantes à hotte de 14 mm, dos à 9°, bouches
672 + 672 + 912 = **22,6 cm²**.

**Contrôles du modèle gelé** : 57 476 triangles, étanche, 1 composante connexe, 1 région de
vide, **6 chemins d'air continus libres sur 6**.

### Grandeurs de référence — fixes pour tout le dossier

| symbole | nom | valeur | → annexe |
|---|---|---|---|
| `S` | surface de référence | 0,878 m² | §5, §6 |
| `b` | envergure | 1,400 m | §5, §6 |
| `c` | corde aérodynamique moyenne | 0,7196 m | §5, §6 |
| `xref` | point de réduction du calcul | 1,1915 m | §7 |
| `xcg` | centre de gravité, selle pleine | **1,2564 m** | §8 |
| `zcg` | hauteur du centre de gravité | **−0,0106 m** | §7 |
| `xF` | foyer | 1,3066 m | §8 |
| `ρ` | masse volumique de l'air | 1,225 kg/m³ | §16 |

---

## 4. Aérodynamique propre — mesurée

→ **annexe §6** pour les définitions de coefficients, **§6.2** pour les dérivées.

**Polaire à 50 m/s**, sept incidences calculées, moments au point de réduction :

| `α` | 0° | 6° | 9° | 12° | 18° | 21° |
|---|---|---|---|---|---|---|
| `Cz` | 0,009 | 0,297 | 0,454 | 0,602 | 0,809 | 0,871 |
| `Cx` | 0,016 | 0,027 | 0,051 | 0,093 | 0,234 | 0,305 |
| finesse `Cz/Cx` | 0,6 | **10,9** | 8,9 | 6,5 | 3,5 | 2,9 |
| `Cm` à 1 191,5 | −0,009 | −0,049 | −0,077 | −0,102 | −0,137 | −0,140 |
| `DC60` | 0,089 | 0,167 | 0,166 | 0,207 | 0,132 | **0,383** |

**Pas de `Cz` maximal avant 21°, et `dCm/dα` reste négatif partout jusqu'à 18°** : l'avion est
stable en tangage sur tout son domaine. *(Le point à 15° était sous-convergé et n'a jamais été
relancé ; il est exclu.)* Pente de portance `Czα` = +2,98/rad, `Cmα` = −0,18/rad.

La traînée induite domine dès 9° d'incidence — conséquence directe d'un allongement de 2,23 —
et c'est elle qui plafonne la finesse à 10,9.

### Dérapage — trois incidences mesurées à β 8°

| | `α` 3° | `α` 8° | `α` 14° |
|---|---|---|---|
| `Cz` | 0,157 | 0,403 | 0,677 |
| `Clβ` /rad | −0,0120 | −0,0332 | **−0,0607** |
| `Cnβ` /rad | +0,1656 | +0,1600 | **+0,1106** |
| `DC60` | 0,235 | 0,248 | 0,270 |

**`Cyβ` = −0,693/rad**, mesuré et confirmé par le transport de `Cnβ` (−0,695).

**`Cnβ` tient jusqu'à 8° puis s'effondre** : −0,0011 par degré de 3 à 8°, **−0,0082 par degré
de 8 à 14°**. C'est le masquage de la dérive par le fuselage et l'aile à forte incidence, et
c'est **la contrainte dimensionnante de tout le §10**. `Clβ` à portance nulle vaut +0,0015/rad
brut, soit zéro ; transporté en `z` au CG réel, **−0,0038**.

### Elevons

| | au point de réduction | **au CG réel** |
|---|---|---|
| `Cmδ` par degré | +0,0104 | **+0,0084** |
| `Czδ` par degré | −0,0219 | −0,0219 *(invariant)* |

Loi de traînée de trim, calée sur un seul braquage mesuré : **`ΔCx_trim` = 9,2·10⁻⁵ · δ²**.

---

## 5. Foyer, marge statique, polaire équilibrée

→ **annexe §8**.

> `xF = xref − c · (dCm/dα)/(dCN/dα)` · `SM = (xF − xcg)/c` · `δ = −Cm(xcg)/Cmδ`

**Foyer `xF` = 1 306,6 mm**, ajusté sur 0-12°. Le foyer **local** par segment vaut 1 306 mm
(0-12°), 1 299 mm (12-18°) et **1 218 mm** (18-21°). Ce recul brutal de 81 mm est le
**cabrage** : c'est la raison première du plafond de 18°, la seconde étant le `DC60` à 0,383.

**Polaire équilibrée, cellules vides, `xcg` 1 256,4 :**

| `α` | `Cz` propre | elevon `δ` | **`Cz` équilibré** | traînée de trim |
|---|---|---|---|---|
| 6° | 0,297 | **2,6°** | 0,240 | 0,8 N |
| 9° | 0,454 | **4,2°** | 0,362 | **2,2 N** |
| 12° | 0,602 | 5,6° | 0,479 | 3,9 N |
| **18°** | 0,809 | **7,2°** | **0,651** | 6,4 N |
| 21° | 0,871 | 6,6° | **0,725** | 5,5 N |

**Cellules pleines, `xcg` 1 228,9** : le CG avançant de 28 mm, le trim coûte le double —
**10,0° à 18°** pour 12,5 N, et `Cz` maximal équilibré 0,654.

**0,38° d'elevon par degré d'incidence.** La traînée de trim en croisière vaut **2,2 N, soit
10 % de la traînée externe à portance nulle** — et non les 7,9 N mesurés à 8° de braquage, la
loi étant quadratique : (8/4,2)² = 3,6.

**Équilibrer coûte 18 % de portance.** C'est tout l'écart entre la polaire propre, qui est ce
que le calcul CFD donne, et la polaire équilibrée, qui est ce que l'avion fait réellement.

---

## 6. Masses, centrage, inerties

→ **annexe §15** pour les inerties, **§3.4** pour le centrage.

| configuration | masse | `xcg` | `SM` | `zcg` | `n` limite | `T/W` |
|---|---|---|---|---|---|---|
| à vide | 8 563 g | 1 257,7 | 6,80 % | −14,5 | — | — |
| **selle pleine, cellules vides** | **9 914 g** | **1 256,4** | **6,97 %** | −10,6 | **10,3 g** | **1,15** |
| cellules à 50 % | 11 571 g | 1 240,7 | 9,16 % | — | 8,8 g | 0,99 |
| cellules pleines | 13 227 g | 1 228,9 | 10,79 % | −18,4 | 7,7 g | 0,86 |

**Plage de CG utilisable 1 220 à 1 270 mm. Plancher de marge de 5 % atteint à
`xcg` = 1 270,6 mm, soit 14,2 mm de course restante.** Le CG **recule de 28 mm** à mesure que
les cellules se vident : **la marge minimale est en fin de vol**, pas au décollage. CG latéral
−1,5 mm.

**Inerties**, corrigées du drapage mixte :

| | selle pleine | cellules pleines |
|---|---|---|
| `Ixx` (roulis) | **0,214** | **0,378** |
| `Iyy` (tangage) | 1,550 | 1,615 |
| `Izz` (lacet) | 1,704 | 1,926 |
| `Ixz` (produit) | +0,028 | +0,035 |

en kg·m². `Ixx` est **17 à 27 % plus faible** qu'avec un drapage D2 uniforme : les 301 g
retirés sont tous au-delà de y 340, donc avec un grand bras, et l'inertie dépend du **carré**
de la distance à l'axe.

**Contrôle voxélique au pas de 4 mm sur 52 éléments : 313 009 voxels, zéro interférence non
déclarée, zéro élément hors enveloppe.**

**Les 52 éléments implantés pèsent 5 807 g** : propulsion 1 915, structure 978, train 940,
avionique 787, carburant 582, servos 360, admission 245. Le reste de la masse à vide,
**2 756 g**, est le drapage : 528 g par panneau d'aile, 1 108 g de peau de fuselage, 250 g de
dérives, 300 g de finition.

**Gyro** : PowerBox iGyro SAT II, 7 g, 20 × 20 × 8 mm, implanté à x 620-640, y 0, z +30 à +38,
branché sur le SR2 déjà à la nomenclature. Les 7 g placés à x 630 **avancent** le CG de
0,6 mm : c'est le seul équipement du dossier dont l'ajout améliore le centrage.

---

## 7. Carburant

→ **annexe §3.9** pour « la selle » et « les cellules ».

| | brut | **utile** | masse | autonomie seule |
|---|---|---|---|---|
| réservoir-selle | 1 853 cm³ | **1,67 L** | 1 351 g | **3,1 min** |
| cellules de bord d'attaque, y 118-340 | 4 648 cm³ | **4,09 L** | 3 313 g | 7,5 min |
| **total** | | **5,76 L** | **4 664 g** | **10,6 min** |

**1,67 L font 3,1 minutes : les cellules d'aile ne sont pas une option.** L'emprise s'arrête à
y 340 plutôt qu'à y 420 — cela coûte 1,8 min d'autonomie et économise **56 % de l'inertie de
roulis ajoutée**. Consommation 440 g/min.

**Ordre d'alimentation imposé** : cellules → selle (collecteur) → UAT → moteur.

---

## 8. Propulsion et entrée d'air

→ **annexe §10** pour toutes les formules, **§3.5** pour le vocabulaire.

**KingTech K-142G4** : 140 N nominal, 1 300 g, Ø92 × 235 mm, 440 g/min, EGT max 750 °C.

| | valeur |
|---|---|
| débit d'air `ṁ_air` | **0,322 kg/s** |
| débit de gaz au jet `ṁ_jet` | **0,3293 kg/s** |
| face compresseur | Ø82 à x 1 375, 5 280,4 mm² |
| plan de jet | Ø52 à x 1 610, 2 123,5 mm² |
| vitesse / température / Mach du jet | **416,3 m/s**, 947,8 K statiques, **Mach 0,69** |
| **poussée brute** `ṁ_jet · V_jet` | **137,1 N** |

### Bilan installé, aux deux vitesses mesurées

| | 50 m/s | 104 m/s |
|---|---|---|
| traînée de captation `ṁ_air · V∞` | 16,1 N | **33,5 N** |
| poussée aux faces moteur | 121 N | 103,6 N |
| traînée interne | 15,9 N | 24 N |
| **poussée installée** | **111,3 N** | **79,5 N** |
| traînée externe `Cx · q · S` | 20,4 N | 81,4 N |
| **effort net** | **−90,8 N** | **+1,9 N** |

**Tout l'écart de poussée entre les deux vitesses est la traînée de captation.** Le passage de
l'éjecteur à la tuyère directe a rapporté **21 N de traînée interne** (37,0 → 15,9) et porté la
poussée installée de 86,2 à 111 N. `q` vaut 1 531 Pa à 50 m/s et **6 625 Pa à 104 m/s** : 4,3
fois plus.

### Entrée d'air — validée, avec une limite d'emploi

| | 50 m/s | **104 m/s** |
|---|---|---|
| rapport de captation `A_capture/A_bouche` | 0,74 | **0,40** |
| **`DC60`, champ moyen** | **0,092** | **0,229** |
| `DC60`, instantanés | 0,091 ± 0,002 | **0,234 ± 0,030** |
| retour d'écoulement côté fuselage | aucun | **4,8 cm²** |
| giration moyenne / maximale | 3,4° / 23,6° | 4,1° / 23,8° |
| perte de pression totale entrée → face | 581 Pa | 929 Pa |

**La bouche est trop grande pour le débit à grande vitesse** : 21,5 cm² sur 34,1 débordent à
104 m/s, et le filet doit tourner d'une cinquantaine de degrés autour d'un bord de 1 mm, où il
décolle. Loi ajustée sur deux points : `DC60 ≈ 0,403 · débordement − 0,013`.

**Tout le domaine de manœuvre est propre** — la dégradation ne commence qu'au-delà de **70 m/s**
— et le coût en performance n'est que de **1 à 3 N**. Seuil de risque de pompage : 0,30 ; on
reste à 0,229 au pire point mesuré. **La giration n'est pas un sujet** : les 23,6° de maximum
sont présents au point le plus propre, donc décorrélés du `DC60`.

**Remède possible, purement interne** : porter la cloche de lèvre de 3 à 6-8 mm côté fuselage.
**Ne pas réduire la bouche** — ce serait le dégel de la forme externe.

---

## 9. Performances

→ **annexe §9**.

> `Vs = √(2mg/(ρ·S·Cz_max))` avec le `Cz_max` **équilibré** · `n = Cz·q·S/(mg)` ·
> `R = V²/(g·√(n²−1))`

| | valeur |
|---|---|
| **`Vmax` en palier** | **103 m/s · 371 km/h** (102,6 en vol équilibré) |
| piqué vertical plein gaz / mi-gaz / ralenti | 147 / 128 / **114 m/s** |
| **décrochage équilibré `Vs`** | **57 / 63 / 69 km/h** |
| charge alaire `m/S` | 112,9 à 150,6 g/dm² |
| `T/W` | 1,15 / 0,99 / 0,86 |
| autonomie | 3,1 / 6,8 / **10,6 min** |

**Il n'y a aucune réserve de poussée au point rapide** : l'effort net est nul à 103 m/s.

**Virage soutenu**, traînée de trim comprise :

| | 108 km/h | **130 km/h** | 180 km/h |
|---|---|---|---|
| **cellules vides** | 3,20 g / 30 m | **4,01 g / 34 m** | 6,15 g / 42 m |
| cellules à 50 % | 2,57 g / 39 m | 3,23 g / 43 m | 4,94 g / 53 m |
| cellules pleines | 2,15 g / 48 m | 2,70 g / 53 m | 4,13 g / 64 m |

**Les 40 m de rayon qui bloquaient le projet depuis la révision C sont battus en vol
équilibré** — mais les 34 m sont une performance de **fin de vol**, cellules vides.

---

## 10. Mécanique du vol — le poste qui impose le gyro

→ **annexe §14** pour le modèle à quatre états et la lecture des modes.

Dérivées **mesurées** : `Clβ`, `Cnβ` (trois incidences), `Cyβ`. Dérivées d'amortissement
**calibrées** puis gelées : `Clp` −0,2195, `Cnr` −0,1000, `Clr` +0,0325, `Cnp` −0,020. Trois
cibles ont été ajustées ; la quatrième — le temps de doublement du mode spiral — est sortie
juste sans avoir été forcée, ce qui est le seul contrôle de cohérence disponible.

### Roulis hollandais — critère `ζ ≥ 0,08`

| état | `Vs` | 1,3 `Vs` | **1,4 `Vs`** |
|---|---|---|---|
| cellules vides | 57 km/h | 74 km/h → **0,103** | 80 km/h → **0,110** |
| cellules à 50 % | 63 km/h | 82 km/h → **0,089** | 89 km/h → **0,096** |
| cellules pleines | 69 km/h | 90 km/h → **0,081** | 97 km/h → **0,087** |

1,3 `Vs` repasse tout juste le critère, mais **la consigne reste 1,4 `Vs`** : 0,081 ne dépasse
le critère que de 1 %, moins que l'incertitude des quatre dérivées calibrées. Fréquence
≈ 1,4 Hz. `|φ/β|` vaut **0,93 à 1,09** à 1,4 `Vs` : le balancement d'aile **se verra**.

**Ajouter de la dérive est contre-productif** : +50 % de surface fait *baisser* `ζ` de 0,078 à
0,073, parce que la surface ajoutée augmente `Cnβ` et donc la pulsation propre plus vite
qu'elle n'augmente l'amortissement. **L'amortisseur de lacet est le seul remède** :
`ΔCnr` = −0,05 porte `ζ` à 0,104, ce qui demande **≈ 6° de gouvernail par rad/s** — un gain
faible, à la portée du gyro implanté.

Le même gyro protège aussi le pied de dérive en piqué : β 8° à 104 m/s équivaut à β 4° à
147 m/s, et c'est lui qui maintient β sous 4° dans ce cas.

### Autres modes

| mode | valeur | jugement |
|---|---|---|
| spiral | divergent, `T2` **26 à 37 s** | sans conséquence pour un pilote attentif |
| amortissement en roulis `τ` | **0,05 à 0,17 s** | très vif → courses réduites et expo aux premiers vols |
| oscillation d'incidence | `ζ` 0,41 à 0,62, 0,84 à 2,13 Hz | aucun problème |

**L'anhédral reste à 6°, définitivement.**

---

## 11. Structure

→ **annexe §12** pour Schrenk, Bredt, `EI`, `GJ`, **§3.6** pour le vocabulaire.

**Charge limite 1 000 N, ultime 2 250 N** (coefficient 2,25), soit **10,3 g cellules vides,
8,8 g à moitié, 7,7 g pleines**. Le même avion n'a pas le même facteur de charge selon sa
masse : le placard doit donner trois valeurs, pas une.

**C'est l'avion léger qui dimensionne** — effet d'allègement d'inertie : le carburant de bord
d'attaque retire **22 % du moment d'emplanture** (178,9 N·m ultime cellules vides contre 139,7
pleines).

### Architecture de caisson

| pièce | définition |
|---|---|
| longeron principal | droit en plan de (y 110, x 1 150) à (y 700, x 1 666), flèche 41,2°, **développée 786,3 mm**, âme 75 → 19 mm |
| longeron arrière | sur la charnière, **développée 582,5 mm**, âme 36 → 10 mm |
| **pas de clé d'aile** | impossible : les conduits occupent l'axe à chaque station de longeron |
| caisson central | ponts à z +50 et −52, âmes à y ±102, de x 1 150 à 1 364 ; couple d'emplanture **1 055 N limite / 2 373 N ultime** sur 75 mm de hauteur |
| reprises en tandem | caisson central et cadre F5 (x 1 587), base 325 mm |
| cadre F6 | x 1 760 ; ramène la charge de pied de dérive à 356 N par cadre au lieu de 879 |
| âmes de dérive | une par côté, x 1 480-1 800, y ±90 |

`GJ` à l'emplanture = **37 000 N·m²**, caisson de 27,5 % à 78 % de corde. Flux de cisaillement
3,5 N/mm à l'emplanture, soit 7 MPa dans une peau de 0,5 mm pour 80 admissibles.

**Drapage** : ni la flexion, ni la torsion, ni le flottement ne dimensionnent — il ne faudrait
que 5,3 mm² de semelle pour la résistance, contre 7,5 à 15 retenus. **Retenu : drapage mixte**,
D2 jusqu'à y 340 et D1 au-delà, **528 g par panneau**, soit 301 g de moins que le D2 uniforme,
ce qui rend 5,8 mm de course de centrage, 0,03 de `T/W` et **26 % d'inertie de roulis**.

### Autres postes

| poste | valeur |
|---|---|
| **pied de dérive** | **61,1 N·m ultime** à β 8° / 104 m/s — effort local le plus élevé de la machine *(liaison dessinée, §12)* |
| elevons | 21 kg·cm par servo à 8° / 104 m/s, 39 à 15° → **4 servos de 40 kg·cm, choisis sur la raideur** |
| **train** | **421 N par jambe principale** à 2,5 m/s cellules pleines, 312 N vides — **non confronté à une fiche de retract** |
| tube de poussée | s'allonge de **2,75 mm** ; plan d'appui **unique** à x 1 657, deux extrémités libres |

---

## 12. Liaison de pied de dérive — pré-dimensionnée le 30/11

→ **annexe §12** et **§3.6**. Document détaillé : *Liaison de pied de dérive — révision J*.

C'était le dernier poste sans aucun dessin. Il a maintenant un **principe et un
pré-dimensionnement à la main**, pas une validation.

| | limite | ultime (×2,25) |
|---|---|---|
| effort par dérive, β 8° / 104 m/s | 181 N | **407 N** |
| moment de pied (bras 150 mm) | 27,2 N·m | **61,1 N·m** |
| cas de piqué plein gaz sans gyro (β 8° / 147 m/s) | — | 122 N·m |
| torsion de pied (centre de poussée à 10 % de corde) | — | 12,3 N·m |

**Principe retenu : dérive encastrée et liée par stratifié, pas un joint collé en bout.** Un
joint à plat est exclu, parce que le moment ouvrirait le côté tendu en **pelage**, le mode où
une colle époxy est la plus faible. La solution est que ce ne soit pas la colle qui travaille :
caisson de dérive continu à travers la peau et descendant au plateau de fond à z −45
(**encastrement `h_e` ≥ 100 mm**), congé stratifié de **rayon ≥ 8 mm** recouvert de 2 plis de
carbone sergé 200 g/m² et 1 pli de verre avec **recouvrement ≥ 40 mm**, âme liée aux cadres F5
et F6 par cornières de verre, semelle UD sur le chant bas, plateau de fond en CTP 8 mm, et
quatre tiges de carbone Ø3 en fusibles contre la perte de collage par vibration. Rien de
démontable.

| contrôle | résultat | admissible | marge |
|---|---|---|---|
| contrainte de peau en flexion, 61,1 N·m | **25,3 MPa** | ≈ 200 MPa | **≈ 8** |
| id. au cas de 122 N·m | 50,6 MPa | ≈ 200 MPa | ≈ 4 |
| pression d'appui sur le chant de fente | 0,20 MPa | quelques MPa | > 10 |
| cisaillement de recouvrement 40 mm | 0,29 MPa | ≈ 8 MPa | > 25 |
| arrachement au congé R 8 | **1,4 MPa** | ≈ 10 MPa | **≈ 7** *(2,6 à R 3)* |
| flux de cisaillement de torsion | 1,2 N/mm | — | négligeable |

**La liaison n'est pas limitée par la résistance, mais par la qualité d'exécution** : le rayon
de congé, la continuité des fibres à travers la fente, le recouvrement. À R 3 au lieu de R 8,
la marge d'arrachement tombe de 7 à 2,6.

**Essai de validation à faire avant le premier vol** : éprouvette de 120 mm de large, même
stratification, encastrée sur 100 mm, chargée à 407 N à 150 mm du pied, puis poussée à
122 N·m, puis 1 000 cycles entre 0 et 50 % de la limite. Critère de rejet : toute fissure du
congé ou tout décollement avant 61,1 N·m.

---

## 13. Aéroélasticité — fermée

→ **annexe §13** pour Theodorsen, la méthode k et les paramètres réduits.

| drapage | cellules | `f` flexion | `f` torsion | **`V` flottement** | `V/Vmax` |
|---|---|---|---|---|---|
| **D1 minimum** | **pleines** | 137 Hz | 334 Hz | **491 m/s** | **4,8** |
| D2 standard | pleines | 174 Hz | 315 Hz | 500 m/s | 4,9 |
| D1 minimum | vides | 150 Hz | 472 Hz | 720 m/s | 7,0 |

**Le cas critique est l'aile pleine** : le carburant ajoute de l'inertie de torsion sans
raideur, et il **abaisse** la vitesse de flottement de 32 % — l'inverse de ce qu'affirmait le
dossier de charges. Même rapporté au piqué vertical plein gaz (147 m/s), il reste **3,3 fois de
marge**.

Paramètres réduits de la section représentative : `μ` 5,6 · `rα²` 0,40 · `xα` **+0,27** ·
`a` −0,30 · `σ` 0,44, pour une **demi-corde de section `b` = 0,193 m** — ni l'envergure, ni la
demi-MAC. **`xα` positif** signifie que le centre de gravité de la section est derrière l'axe
élastique — la configuration qui favorise le flottement, et qu'on ne peut pas corriger par
équilibrage de masse sur un elevon à charnière en bord de fuite. D'où le recours à la raideur
et au contrôle du jeu. L'axe élastique est entre 28 et 50 % de corde selon l'hypothèse, et le
résultat ne varie que de 11 %.

**Divergence** : 1 699 m/s pour une aile droite équivalente, **repoussée à l'infini par la
flèche**, qui vrille l'aile à piquer donc dans le sens stabilisant.

**Flottement de gouverne exclu** par un écart de fréquences de 3 à 7. **Le seul mécanisme
ouvert est le jeu** : sur la plage de jeu la raideur est nulle, ce qui permet un cycle limite
quelles que soient les fréquences. **Limite : 0,5° total mesuré au bord de fuite**, à étendre
aux gouvernails de dérive.

**Raideur des servos** : `δ_obtenu = δ_commandé/(1 + K_aéro/K_servo)`. Un servo de 40 kg·cm mou
**perd 23 % de l'autorité d'elevon** à 104 m/s. Les servos se choisissent donc sur leur raideur
autant que sur leur couple — ce qui ne figurait dans aucun cahier des charges avant ce calcul.

---

## 14. Thermique

→ **annexe §11** pour Dittus-Boelter, le rayonnement et les bilans.

| | 25 m/s | 50 m/s | 104 m/s |
|---|---|---|---|
| lèvre de sortie, x 2 000 | **648 °C** sur 3 cm² | 458 °C sur 2 cm² | 458 °C sur 2 cm² |
| paroi intérieure du tube | 702 °C | 699 °C | — |
| **débit des ouïes** | **0,127 kg/s** | 0,125 | **0,112** |

**La ventilation est entraînée par le jet, pas par le vent** : le débit **baisse** quand la
vitesse monte. Le refroidissement est donc disponible au point fixe et au roulage, ce qui est
exactement là où on en a besoin.

| | valeur |
|---|---|
| puissance à évacuer | **≈ 2,9 kW** |
| échauffement de l'air de baie | **23 à 26 K** |
| surdimensionnement du débit | **facteur 2,6** |
| paroi extérieure du tube, 25/50/104 m/s et point fixe | 271 / 387 / 475 / **557 °C** |
| coefficient d'échange côté gaz `h` | **440 ± 50 W/m²·K** *(trois méthodes, ±11 %)* |
| coefficient côté baie | 44 W/m²·K |
| température de récupération `Tr` | 742 °C, contre 702 mesurés |

**Le problème n'est pas la température d'air, c'est le rayonnement.** Le tube arrière émet
**15,9 kW/m²**, et une pièce concentrique à 27 mm atteindrait 97 à 125 °C — à comparer à une
`Tg` d'époxy de 100 à 130 °C. **Le rayonnement ne voit pas l'air** : augmenter la ventilation
ne protège pas une pièce qui fait face à une paroi chaude.

**Parade : garnissage réfléchissant du pourtour de baie, 35 g**, qui divise le couplage
radiatif **par 23**. Tenir le tube à 150 °C est physiquement inatteignable — la ventilation
plafonne à 306 °C de paroi — et c'est pourquoi on protège les pièces voisines au lieu de
refroidir le tube.

**Pièces imposées par la thermique** : anneau d'inox de lèvre 20 × 0,5 mm (28 g) ; écran
céramique Ø104 (150 g), qui se cale entre **186 et 220 °C** ; **pattes de tube existantes
suffisantes** — leur pied se cale à 58 °C, aucune entretoise n'est nécessaire.

**Dilatation du tube : 2,75 mm**, pour 390 mm d'inox à 423 °C de paroi moyenne. La valeur est
très sensible à cette moyenne, qu'il faut donc toujours citer avec elle.

---

## 15. Limitations de vol

→ document détaillé : *Placard de limitations et carte de premier vol — rev J*.

1. Incidence **18° maximum**.
2. Charge limite **1 000 N** — **10,3 / 8,8 / 7,7 g** selon le remplissage.
3. Approche à **1,4 `Vs`** : **80 / 89 / 97 km/h**.
4. **Gyro de lacet obligatoire** — gain ≈ 6°/(rad/s).
5. **Pas d'atterrissage cellules pleines.**
6. Pas de plein gaz tenu au-delà de **90 m/s**.
7. Manette réduite en piqué prolongé.
8. **Ne pas explorer le décrochage lent** — le comportement en lacet y est inconnu.
9. Jeu d'elevon **< 0,5°** ; *dual rate* au-delà de 70 m/s.
10. Courses de roulis réduites et exponentiel de 30 % aux premiers vols.

**Au premier remplissage des cellules, le trim d'elevon doit augmenter d'environ 0,9°** : le CG
avance de 28 mm, donc il faut davantage de braquage à cabrer.

---

## 16. Ce qui n'est pas validé

C'est la liste à relire avant d'engager une dépense ou un vol.

1. **Les quatre dérivées d'amortissement latérales sont calibrées, pas mesurées.** Les
   comparaisons entre états sont fiables ; la valeur absolue de `ζ` ne l'est pas — et le
   critère est frôlé cellules pleines (0,081 pour 0,080 exigé).
2. **`Cmq` = −1,20 est une estimation.** Sans conséquence : la marge sur l'oscillation
   d'incidence est énorme.
3. **`Cnβ` au-delà de 14° est extrapolé.** Le comportement en lacet au décrochage est
   **inconnu**, d'où la limitation n° 8.
4. **Le flottement est calculé en section représentative, aérodynamique 2D.** C'est l'ampleur
   de la marge (4,8 ×) qui rend le résultat solide, pas la finesse du modèle.
5. **La loi `DC60` = f(débordement) est ajustée sur deux points.**
6. **Les 421 N par jambe principale n'ont jamais été comparés à une fiche de retract.**
   **Bloquant pour l'achat** — c'est le seul point qui peut encore obliger à changer une pièce
   achetée.
7. **La liaison de pied de dérive est pré-dimensionnée, pas validée** : la cote
   d'encastrement réelle n'a pas été relue sur la CAO, les admissibles sont des ordres de
   grandeur d'atelier, **la fréquence propre de la dérive n'a pas été calculée**, et les
   moments de charnière des gouvernails de dérive ne sont pas dans le calcul. L'essai
   d'éprouvette du §12 est à faire avant le premier vol.

### Les quatre calculs restants — aucun bloquant

1. **Corriger `parametres.py`** : `x_cg` porte 1,2589 m au lieu de **1,2564**, ce qui fausse le
   terme de transport de 0,0937 au lieu de 0,0902 ; et `z_cg` vaut 0, ce qui empêche le
   post-traitement d'appliquer le transport en `z` de `Clβ`. Le bloc moteur de ce fichier
   décrit encore le **JetCat P100-RX** (0,23 kg/s, 434,7 m/s, 725 °C) — sans effet sur les
   campagnes, que `campagne.py` surcharge avec les bonnes valeurs K-142G4, mais faux pour tout
   calcul lancé à la main.
2. Un cas à 104 m/s avec la **cloche de lèvre portée à 6-8 mm**.
3. Un cas à 104 m/s **ouïe ventrale fermée**.
4. Un **second braquage d'elevon à δ −4°**, pour affranchir la loi de traînée de trim d'un
   point unique.

---

## 17. Où trouver quoi

| ce que vous cherchez | document |
|---|---|
| le vocabulaire, les formules, les unités, l'index des symboles | **Annexe — lexique, formules, unités et conventions** |
| tous les chiffres finaux, et la table des valeurs périmées | **Référence rev J — synthèse définitive** |
| la géométrie, les 33 DXF, les 14 pièces 3D, la nomenclature cotée | Dossier CAO rev J — modèle et nomenclature |
| les limitations et la carte de premier vol | Placard de limitations et carte de premier vol |
| le dessin de pied de dérive | Liaison de pied de dérive — révision J |
| *comment* on est arrivé là, révision par révision | les notes de campagne, de la rev D à la rev J |

Le dépôt `RC_CFD` porte les scripts, les géométries et les dépouillements. La géométrie se
régénère depuis `geometrie/geomE.py` ; la chaîne complète est au §8 du dossier CAO.

---

## 18. Concordance avec l'annexe

L'annexe avait été écrite le 14/11, **avant** l'ajout du gyro et la correction du centrage.
Ses formules et ses définitions étaient justes, mais six de ses valeurs d'illustration étaient
antérieures. **Elle a été alignée le 30/11** ; les deux documents disent maintenant la même
chose. Trace de ce qui a changé, pour quiconque aurait travaillé sur l'ancienne version :

| ce que l'annexe disait avant le 30/11 | là | valeur retenue |
|---|---|---|
| `xcg` = 1,2570 m ; CG 1 257,0 / 1 229,2 mm | §3.4, §5 | **1,2564 m** ; 1 256,4 / 1 228,9 mm |
| `ΔCm` = +0,0910 · `CN` | §7, §17 | **+0,0902 · `CN`** |
| marge statique 6,89 %, course 13,6 mm | §3.4, §8 | **6,97 %**, course **14,2 mm** |
| 51 éléments, 312 919 voxels | §3.8 | **52 éléments, 313 009 voxels** |
| dilatation du tube 3,1 mm | §11.3 | **2,75 mm** *(la formule est à citer avec la paroi moyenne : 423 °C, non 483)* |
| `Cnβ` « +0,166 à +0,111 » sans plus | §6.2 | exact, mais la chute est **non linéaire** : −0,0011/° jusqu'à 8°, puis −0,0082/° |

Trois précisions ont par ailleurs été ajoutées à l'annexe à cette occasion :

- **Le `b` du chapitre aéroélasticité** est la demi-corde de la **section représentative**,
  soit **0,193 m** — ni l'envergure (1,400 m), ni la demi-MAC (0,360 m), que la mention
  « c/2 » laissait calculer à tort. Prendre l'envergure fausse `μ` et `rα²` d'un facteur 52.
  C'est exactement la collision que le §18.2 de l'annexe désigne comme la plus dangereuse.
- **Une entrée « pelage »** au dictionnaire des termes de structure, et un paragraphe
  *« encastrement d'une dérive »* au §12 avec `H = M/h_e` et `p = q/R`, puisque c'est le
  raisonnement qui fonde le dessin de pied de dérive.
- **Un avertissement sur `parametres.py`** au §17, pour que personne n'exploite un
  dépouillement sans savoir que `x_cg` et `z_cg` du fichier ne sont pas les valeurs finales.
