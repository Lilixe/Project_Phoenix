# ANNEXE — lexique, formules, unités et conventions

Document d'accompagnement du dossier du Phoenix. Il rassemble **tout le vocabulaire,
toutes les formules et toutes les conventions** du projet, de façon qu'un lecteur extérieur
au domaine puisse ouvrir n'importe quel document technique et le comprendre sans rien
chercher ailleurs.

**Notation** : les indices sont écrits à la suite, sans typographie particulière. `Cz` se lit
« C indice z », `Clβ` « C indice l bêta ». Les exposants sont notés `^` : `Re^0,8`.

> **Révisé le 30/11/2026.** Les valeurs d'illustration ont été alignées sur le centrage
> définitif (gyro compris) : `xcg` 1,2564 m, transport +0,0902·`CN`, marge 6,97 %, 52 éléments
> implantés, dilatation de tube 2,75 mm. Le §13 précise en outre que son `b` est la demi-corde
> de la **section représentative** du calcul de flottement, et non la moitié de la MAC.
> Les formules et les définitions sont inchangées.

### Sommaire

| | | |
|---|---|---|
| **§1** | Les dix idées qui suffisent | *à lire en premier* |
| **§2** | Repères et conventions de signe | *le piège n°1 du dossier* |
| **§3** | **Dictionnaire** — 3.1 formes · 3.2 efforts · 3.3 commandes · 3.4 stabilité · 3.5 propulsion · 3.6 structure · 3.7 aéroélasticité et thermique · 3.8 calcul · 3.9 jargon du projet | *le cœur* |
| **§4** | Unités, conversions et pièges | |
| **§5** | Grandeurs de référence | |
| **§6-15** | Les formules, par discipline | |
| **§16** | Constantes et matériaux | |
| **§17** | Comment lire un dépouillement CFD | *exemple commenté* |
| **§18** | **Index des symboles** et collisions de notation | *pour retrouver un symbole* |

---

## 1. Les dix idées qui suffisent à comprendre le dossier

**1. Un avion, c'est quatre forces.** La **portance** le soutient, le **poids** le tire vers
le bas, la **poussée** l'avance, la **traînée** le retient. En vol stabilisé, portance =
poids et poussée = traînée.

**2. On ne travaille jamais en newtons, mais en coefficients.** Une force dépend de la
vitesse et de la taille de l'avion ; un coefficient n'en dépend pas. C'est ce qui permet de
comparer deux géométries et de prédire une vitesse à partir d'un calcul fait à une autre.
Tous les « C quelque chose » du dossier sont des coefficients. *(→ §6)*

**3. La pression dynamique est la monnaie commune.** `q = ½ρV²`. Multipliée par la surface
de l'aile et par un coefficient, elle donne une force. Elle croît comme le **carré** de la
vitesse : doubler la vitesse quadruple les efforts. C'est pourquoi le passage de 50 à
104 m/s change tout.

**4. Le centre de gravité décide de la stabilité.** Il existe un point, le **foyer**, où
s'appliquent les variations de portance. Si le centre de gravité est **devant** le foyer,
l'avion est stable : il revient tout seul. La distance entre les deux, rapportée à la corde,
est la **marge statique**. Ici 7,0 %, pour un plancher accepté de 5 %. *(→ §8)*

**5. Stabiliser coûte de la portance.** Pour tenir l'équilibre, les gouvernes doivent pousser
vers le bas. L'avion équilibré porte donc 18 % de moins que l'avion « propre » calculé en
soufflerie numérique. C'est la différence entre *polaire propre* et *polaire équilibrée*.

**6. Un réacteur ne donne pas sa poussée nominale.** Il faut retirer la **traînée de
captation** (l'air qu'on ralentit en l'avalant freine d'autant), la **traînée interne**
(frottement dans les conduits) et l'installation. Les 140 N du constructeur deviennent 111 N
à 50 m/s et 80 N à 104 m/s. *(→ §10)*

**7. Le compresseur n'aime pas l'air déformé.** Si la pression n'est pas uniforme à son
entrée, il peut **pomper** — décrocher, et s'éteindre. On mesure cette non-uniformité par un
indice, le **DC60**. Au-delà de 0,30, c'est risqué.

**8. Tout ce qui est léger et souple peut flotter.** Le **flottement** est une vibration qui
s'auto-entretient en puisant de l'énergie dans l'écoulement et détruit une structure en
quelques secondes. Ici la marge est de 4,8 fois la vitesse maximale : ce n'est pas un sujet.
Le vrai risque est le **jeu** dans les commandes. *(→ §13)*

**9. Le roulis hollandais est un balancement couplé.** L'avion oscille en lacet et en roulis
en même temps. Il faut qu'il s'amortisse : le critère est **ζ ≥ 0,08**. Ici il est tenu, mais
juste, et un gyro de lacet est nécessaire. *(→ §14)*

**10. Tout se tient.** Alléger l'aile avance le centre de gravité, ce qui augmente la marge,
ce qui réduit le braquage d'équilibre, ce qui réduit la traînée de trim, ce qui augmente la
vitesse — et réduit simultanément l'inertie de roulis, ce qui change le roulis hollandais.
C'est pourquoi tous les chiffres sont recalculés ensemble.

---

## 2. Repères et conventions de signe

### 2.1 Repère géométrique du projet

| axe | sens | plage |
|---|---|---|
| **x** | vers l'arrière, depuis la pointe avant | 0 à 2 000 mm |
| **y** | vers la droite du pilote | ±700 mm |
| **z** | vers le haut, **zéro sur l'axe de la turbine** | −80 à +90 mm |

C'est le repère de la CAO, du modèle CFD et du modèle d'implantation. Toutes les cotes du
dossier — « le longeron à x 1 150 », « les dérives à y ±90 » — s'y rapportent.

> **Attention** : ce n'est pas le repère de la mécanique du vol classique, qui prend x vers
> l'avant et z vers le bas. Les coefficients de moment restent néanmoins donnés dans les
> conventions usuelles de la mécanique du vol (§2.2). C'est la pratique courante : la
> géométrie se décrit dans le repère de l'avion, les efforts dans celui du vol.

### 2.2 Signes des angles et des moments

| grandeur | symbole | positif quand |
|---|---|---|
| incidence | α | le nez monte par rapport au vent relatif |
| dérapage | β | le vent vient de la droite |
| moment de tangage | Cm | **à cabrer** — le nez monte |
| moment de roulis | Cl | **aile droite vers le bas** |
| moment de lacet | Cn | **le nez part à droite** |
| braquage d'elevon | δ | **bord de fuite relevé**, donc à cabrer |

**Ce qu'un avion stable doit vérifier :** `dCm/dα < 0` en tangage (s'il cabre, un moment à
piquer le rappelle) ; `Cnβ > 0` en lacet (il se remet dans le vent) ; `Clβ < 0` en roulis
(c'est l'« effet dièdre », qui relève l'aile basse).

### 2.3 Effort net : la convention la plus piégeuse du dossier

> **effort net = traînée − poussée installée**, compté positif vers l'arrière

- **négatif** → il reste de la poussée, l'avion accélère ;
- **zéro** → vitesse d'équilibre, c'est la définition de Vmax ;
- **positif** → la traînée l'emporte, l'avion décélère.

**Vérification sur les deux points mesurés**, qui valide la convention à 0,06 N près :

| | traînée | poussée installée | net calculé | net mesuré |
|---|---|---|---|---|
| 50 m/s | 20,4 N | 111,3 N | **−90,9 N** | −90,8 N |
| 104 m/s | 81,4 N | 79,5 N | **+1,9 N** | +1,9 N |

**Ce que ça change :** les +1,9 N à 104 m/s sont un excédent de *traînée*. 104 m/s est donc
**au-dessus** de la vitesse maximale, qui vaut 103 m/s. C'est la lecture inverse de ce signe
qui avait fait annoncer 105 m/s pendant trois jours.

---

## 3. Dictionnaire

Chaque entrée donne : **le terme** *(l'anglais)*, le symbole et l'unité s'il y en a, ce que
c'est, et **→** ce qu'il vaut ou ce qu'il décide dans ce projet. Les renvois *(§n)* pointent
vers la formule correspondante.

### 3.1 Formes et surfaces

**Profil** *(airfoil, US ; aerofoil, UK)* — La forme de la coupe de l'aile, vue de côté.
C'est elle qui crée la portance en accélérant l'air sur l'extrados.
→ Ici un NACA à **9 % d'épaisseur** : l'aile fait 9 cm d'épaisseur pour 100 cm de corde.

**Corde** *(chord)* — `c`, en m. La distance du bord d'attaque au bord de fuite, à une
envergure donnée. Elle varie le long d'une aile en flèche.
→ 1 044 mm à l'axe, 210 mm au saumon.

**Corde aérodynamique moyenne, ou MAC** *(mean aerodynamic chord)* — `c`, en m. La corde
d'une aile rectangulaire fictive qui aurait le même moment que l'aile réelle. C'est **la**
longueur de référence du tangage : la marge statique et tous les Cm s'y rapportent. *(§5)*
→ **719,6 mm**. Son bord d'attaque est à x 1 093,4 mm.

**Envergure** *(span)* — `b`, en m. D'un saumon à l'autre. Longueur de référence du roulis
et du lacet.
→ **1 400 mm**.

**Surface de référence** *(reference area)* — `S`, en m². La surface d'aile servant de
dénominateur à tous les coefficients. Conventionnelle : on y inclut la partie noyée dans le
fuselage.
→ **0,878 m²**, soit 87,8 dm².

**Allongement** *(aspect ratio)* — `A = b²/S`, sans unité. Mesure l'élancement de l'aile. Un
allongement élevé réduit la traînée induite ; un allongement faible donne un décrochage doux
et de la portance tourbillonnaire.
→ **2,23**, très bas. Un planeur est à 20, un avion de ligne à 9. C'est le choix du delta.

**Flèche** *(sweep)* — `Λ`, en degrés. L'angle dont le bord d'attaque est incliné vers
l'arrière. Elle retarde les effets de compressibilité et **repousse la divergence en
torsion**.
→ **50°** au bord d'attaque. 45° sur les dérives.

**Dièdre / anhédral** *(dihedral / anhedral)* — `Γ`, en degrés. L'angle dont les ailes
montent (dièdre) ou descendent (anhédral) en s'éloignant du fuselage. Le dièdre augmente la
stabilité en roulis, l'anhédral la réduit.
→ **6° d'anhédral**, pour compenser le dièdre effectif apporté par l'aile haute.

**Bord d'attaque / bord de fuite** *(leading edge, LE / trailing edge, TE)* — L'avant et
l'arrière du profil.

**Emplanture / saumon** *(wing root / wing tip)* — La racine de l'aile, au fuselage, et son
extrémité.
→ Emplanture structurale à **y 110 mm** ; saumon à y 700.

**Becquet, chine, LERX** *(leading-edge root extension, strake)* — Un prolongement en pointe
du bord d'attaque vers l'avant, le long du fuselage. À forte incidence il génère un
tourbillon stable qui ajoute de la portance et **retarde le décrochage**.
→ Apex à x 480, jonction à y 180. C'est lui qui permet de n'avoir **aucun Cz maximal avant
21°**.

**Effilement** *(taper ratio)* — `λ = c_saumon / c_emplanture`, sans unité. Mesure la
réduction de corde vers l'extrémité.
→ 210/1 044 = **0,20**.

### 3.2 Efforts et écoulement

**Portance** *(lift)* — `L`, en N ; coefficient `Cz` (anglais : `CL`). La force
perpendiculaire au vent relatif qui soutient l'avion. *(§6)*
→ Cz va de 0,009 à 0° d'incidence à 0,871 à 21°.

**Traînée** *(drag)* — `D`, en N ; coefficient `Cx` (anglais : `CD`). La force qui s'oppose
à l'avancement. Elle se décompose en traînée **de frottement** (la peau), **de forme** (les
décollements) et **induite** (voir ci-dessous).
→ Cx de 0,016 à 0,305. Traînée externe à portance nulle : **21,2 N à 50 m/s**.

**Traînée induite** *(induced drag)* — La part de traînée qui est le prix de la portance :
l'aile laisse derrière elle deux tourbillons marginaux, et l'énergie qu'ils emportent est
perdue. Elle croît comme `Cz²/A` — donc **fortement sur une aile de faible allongement**.
→ Avec A = 2,23, c'est elle qui domine la traînée dès 9° d'incidence, et qui explique une
finesse de seulement 10,9.

**Effort latéral** *(side force)* — `Y`, en N ; coefficient `Cy`. La force latérale, créée
surtout par les dérives et le flanc du fuselage en dérapage.
→ `Cyβ = −0,693 /rad`, mesuré.

**Effort normal** *(normal force)* — `CN`. La composante perpendiculaire à **l'axe de
l'avion**, par opposition à la portance qui est perpendiculaire **au vent**. À faible
incidence les deux se confondent ; à 18° ils diffèrent de 4 %. *(§6, §7)*
→ C'est CN, et non Cz, qui intervient dans le transport des moments.

**Moment de tangage / de roulis / de lacet** *(pitching / rolling / yawing moment)* —
Coefficients `Cm`, `Cl`, `Cn`. Les trois couples qui font tourner l'avion autour de ses trois
axes : le tangage lève ou baisse le nez, le roulis incline, le lacet fait pivoter le nez
latéralement.

**Incidence** *(angle of attack, AoA)* — `α`, en degrés. L'angle entre l'aile et le vent
relatif. C'est le paramètre de commande de la portance.
→ Domaine utile **0 à 18°**. Au-delà, cabrage et distorsion d'entrée.

**Dérapage** *(sideslip angle)* — `β`, en degrés. L'angle entre l'axe de l'avion et le vent
relatif vu de dessus : l'avion « vole en crabe ».
→ Mesuré à **β 8°** à trois incidences.

**Finesse** *(lift-to-drag ratio, L/D)* — `Cz/Cx`, sans unité. Combien de fois la portance
dépasse la traînée : l'efficacité aérodynamique.
→ Maximale à 6° d'incidence : **10,9**.

**Polaire** *(drag polar)* — La courbe traînée en fonction de la portance, ou le tableau
complet Cz-Cx-Cm en fonction de l'incidence. C'est la carte d'identité aérodynamique.
→ Sept incidences mesurées à 50 m/s. *Polaire propre* = sans braquage ; *polaire équilibrée*
= avec le braquage nécessaire à l'équilibre.

**Pression dynamique** *(dynamic pressure)* — `q = ½ρV²`, en Pa. L'énergie cinétique par
unité de volume de l'air qui arrive. *(§6)*
→ 1 531 Pa à 50 m/s, **6 625 Pa à 104 m/s** — 4,3 fois plus.

**Pression totale** *(total pressure, stagnation pressure)* — `pt`, en Pa. La pression
qu'aurait l'air s'il était arrêté sans perte : statique + dynamique. Sa **perte** le long
d'un conduit mesure la qualité de ce conduit.
→ Perte entrée-face compresseur : 581 Pa à 50 m/s, **929 Pa à 104 m/s**.

**Nombre de Mach** *(Mach number)* — `M = V/a`, sans unité, où `a` est la vitesse du son.
Au-delà de 0,3 l'air cesse d'être incompressible ; au-delà de 0,8 apparaissent les chocs.
→ L'avion vole à **Mach 0,30 au maximum**, donc en incompressible. Mais le **jet** sort à
**Mach 0,69** : c'est pourquoi la condition limite de jet renvoyait des ondes de pression.

**Nombre de Reynolds** *(Reynolds number)* — `Re = ρVD/μ`, sans unité. Le rapport des forces
d'inertie aux forces visqueuses. Il dit si l'écoulement est laminaire ou turbulent, et
gouverne le frottement. *(§11)*
→ Dans le tube de poussée : **2,0·10⁵**, franchement turbulent.

**Couche limite** *(boundary layer)* — `δ`, en mm. La fine couche d'air ralentie par le
frottement contre la peau. Pauvre en énergie, elle dégrade la pression à la face compresseur
si on l'avale.
→ 13,8 mm à x 700 sur le flanc. L'entrée plaquée l'avale entièrement — et c'est moins grave
que prévu.

**Décollement** *(separation)* — Quand l'écoulement ne suit plus la paroi et forme une zone
morte, voire un retour d'écoulement. Coûte de la traînée et crée de l'instationnaire.
→ **4,8 cm² de retour d'écoulement** côté fuselage à l'entrée, à 104 m/s.

**Tourbillon** *(vortex)* — Un enroulement de l'écoulement. Sur un delta il est créé par le
bord d'attaque et le becquet, et **ajoute** de la portance au lieu d'en coûter.

**Sillage** *(wake)* — La traînée d'air perturbé et ralenti laissée derrière un corps.

**Décrochage** *(stall)* — La perte de portance quand l'incidence devient trop grande et que
l'écoulement décolle massivement. *(§9)*
→ Vitesse de décrochage équilibrée : **57 à 69 km/h** selon le carburant embarqué.

### 3.3 Commandes et pilotage

**Gouverne** *(control surface)* — Toute surface mobile servant à piloter. Elle agit en
modifiant la courbure locale du profil, donc la portance locale, donc un moment autour du
centre de gravité.

**Profondeur** *(elevator)* — La gouverne de tangage, qui lève ou baisse le nez.

**Aileron** *(aileron)* — La gouverne de roulis, qui incline l'avion. Elles vont par paire et
travaillent en opposition.

**Elevon** *(elevon)* — Une gouverne **unique qui fait les deux** : contraction de *elevator*
et *aileron*. Les deux elevons bougent ensemble pour le tangage, en opposition pour le
roulis. C'est la solution obligée sur une aile delta sans empennage horizontal.
→ Charnière à **78 % de corde**, de y 130 à 686, **deux segments par demi-aile**, donc quatre
servos.

**Gouvernail de direction** *(rudder)* — La gouverne de lacet, sur la dérive.
→ Un par dérive, servos à x 1 500-1 560. **Nécessaires** : c'est par eux qu'agit le gyro de
lacet rendu obligatoire par les modes latéraux.

**Braquage** *(deflection)* — `δ`, en degrés. De combien la gouverne est tournée.
→ Compté **relevé** ici : bord de fuite vers le haut.

**Équilibrage, trim** *(trim)* — Le braquage nécessaire pour que la somme des moments soit
nulle, donc que l'avion vole sans effort au manche. *(§8)*
→ **2,6° à 6° d'incidence, 7,2° à 18°**, cellules vides.

**Traînée de trim** *(trim drag)* — La traînée supplémentaire due à ce braquage. Elle croît
comme le **carré** du braquage.
→ **2,2 N en croisière**, soit 10 % de la traînée à portance nulle.

**Charnière et moment de charnière** *(hinge, hinge moment)* — `Ch`. L'axe autour duquel
tourne la gouverne, et le couple que l'air exerce pour la ramener à plat. C'est ce couple que
le servo doit vaincre. *(§13)*
→ **21 kg·cm par servo** à 8° de braquage et 104 m/s, 39 kg·cm à 15°.

**Jeu** *(free play, backlash)* — Le débattement mort de la gouverne quand on la remue à la
main, servo bloqué. Dangereux : sur la plage de jeu la raideur est **nulle**, ce qui permet
un cycle limite de flottement quelles que soient les fréquences.
→ **Limite : 0,5° total mesuré au bord de fuite.** C'est le seul mécanisme de flottement
réellement ouvert sur cette machine.

**Dual rate** — Un réglage de radiocommande qui réduit le débattement maximal sur commande.
→ À armer **au-delà de 70 m/s** : le plein débattement y demande plus que les servos ne
peuvent.

**Exponentiel** *(expo)* — Un réglage qui adoucit la commande autour du neutre tout en
gardant le plein débattement aux extrêmes.
→ 30 % recommandés aux premiers vols, l'avion étant très vif en roulis.

**Gyro, amortisseur de lacet** *(gyro, yaw damper)* — Un capteur de vitesse angulaire qui
commande automatiquement le gouvernail proportionnellement à la vitesse de lacet. Il ajoute
de l'amortissement là où l'aérodynamique n'en fournit pas assez.
→ **Obligatoire**, gain ≈ 6° de gouvernail par rad/s.

### 3.4 Stabilité et modes

**Centre de gravité, CG** *(centre of gravity)* — `xcg`, en mm. Le point d'équilibre de
l'avion. Sa position décide de la stabilité et du braquage d'équilibre.
→ **1 256,4 mm** cellules vides, 1 228,9 pleines. Il **recule** de 28 mm quand on consomme.

**Foyer** *(neutral point, aerodynamic centre)* — `xF`, en mm. Le point où s'applique la
*variation* de portance quand l'incidence change. **C'est une propriété de la forme**, pas du
chargement : il ne bouge pas quand on déplace une batterie. *(§8)*
→ **1 306,6 mm**. Il recule fortement au-delà de 18° — jusqu'à 1 218 mm — et c'est ce recul
qui crée le cabrage.

**Marge statique** *(static margin)* — `SM = (xF − xcg)/c`, en % de MAC. La distance entre CG
et foyer. Positive = stable. Plus elle est grande, plus l'avion est « lourd » et sûr, mais
plus le trim coûte cher. *(§8)*
→ **6,97 %**, pour un plancher de 5 % correspondant à un CG de 1 270,6 mm.

**Cabrage** *(pitch-up)* — La tendance de certaines ailes en flèche à cabrer d'elles-mêmes à
forte incidence, parce que l'extrémité décroche avant l'emplanture et que le foyer avance
brutalement. Dangereux parce qu'auto-aggravant.
→ C'est la raison première du **plafond de 18°**.

**Dérivée de stabilité** *(stability derivative)* — La pente d'un coefficient par rapport à
une variable. L'indice dit par rapport à quoi on dérive : `Clβ` = roulis créé par le
dérapage. *(§6.2)*

**Roulis hollandais** *(Dutch roll)* — Un mode oscillatoire couplé : le nez part à droite et
à gauche (lacet) pendant que les ailes montent et descendent (roulis). Le nom vient du
patinage hollandais. Il doit s'amortir. *(§14)*
→ Fréquence ≈ 1,4 Hz, amortissement **0,081 à 0,110** selon l'état, pour un critère de 0,08.

**Taux d'amortissement** *(damping ratio)* — `ζ` (zêta), sans unité. 0 = oscillation
entretenue ; 1 = retour sans dépassement. En pratique, la vitesse à laquelle un balancement
s'éteint.
→ **Critère retenu : ζ ≥ 0,08.**

**|φ/β|** — Le rapport entre l'amplitude de roulis et celle de dérapage dans le roulis
hollandais. Au-dessus de 1, c'est visuellement un **balancement d'aile** ; en dessous de 0,3,
un simple battement de nez.
→ **0,93 à 1,09** à la vitesse d'approche : il se verra.

**Mode spiral** *(spiral mode)* — Un mode lent, non oscillatoire : si l'avion s'incline
légèrement et qu'on ne corrige pas, il s'enfonce doucement dans une spirale. Divergent est
acceptable s'il est lent.
→ Divergent, **temps de doublement 26 à 37 s** : sans conséquence pour un pilote attentif.

**Amortissement en roulis** *(roll subsidence)* — `τ` (tau), en s. La constante de temps de
la réponse en roulis. Petit = vif.
→ **0,05 à 0,17 s** : très vif, d'où les courses réduites aux premiers vols.

**Oscillation d'incidence** *(short-period oscillation)* — Le mode rapide de tangage : une
perturbation en incidence s'amortit en moins d'une seconde. *(§14.3)*
→ 0,84 à 2,13 Hz, ζ de 0,41 à 0,62. **Aucun problème.**

**Phugoïde** *(phugoid)* — Le mode lent d'échange entre vitesse et altitude : l'avion monte
et descend en ralentissant et accélérant, sur des dizaines de secondes. Non étudié ici,
toujours pilotable.

### 3.5 Propulsion

**Turboréacteur, micro-turbine** *(turbojet, micro gas turbine)* — Un moteur qui comprime
l'air, le chauffe en brûlant du kérosène, et le détend dans une turbine puis une tuyère. La
poussée vient de l'accélération du débit d'air.
→ KingTech K-142G4 : 140 N nominal, 1 300 g, 440 g/min de kérosène, 750 °C en sortie.

**Débit massique** *(mass flow rate)* — `ṁ`, en kg/s. La masse d'air qui traverse le moteur
par seconde. Grandeur centrale de tout le bilan propulsif. *(§10)*
→ **0,322 kg/s** d'air avalé, 0,3293 kg/s de gaz éjectés — l'écart, c'est le carburant.

**Poussée brute** *(gross thrust)* — `ṁ_jet × V_jet`, en N. La quantité de mouvement
éjectée, avant toute déduction.
→ **137,1 N**.

**Traînée de captation** *(ram drag, momentum drag)* — `ṁ_air × V∞`, en N. L'air avalé
arrivait à la vitesse de vol et se retrouve ralenti à l'intérieur : cette décélération est
une force vers l'arrière, à retrancher. **Elle croît avec la vitesse de vol.**
→ 16,1 N à 50 m/s, **33,5 N à 104 m/s**. C'est tout l'écart de poussée entre les deux.

**Poussée installée** *(installed thrust)* — Ce qui reste réellement : brute − captation −
traînée interne.
→ **111,3 N à 50 m/s, 79,5 N à 104 m/s.**

**Entrée d'air, manche** *(air intake, inlet, duct)* — Le conduit qui amène l'air de
l'extérieur au compresseur. Son travail est de ralentir l'air en perdant le moins de pression
totale possible et en le livrant **uniforme**.

**Bouche** *(inlet mouth, capture area)* — La section d'entrée. Trop petite elle étrangle,
trop grande elle fait déborder.
→ 3 409 mm² géométriques, **3 130 mm² réellement ouverts** par côté.

**Lèvre** *(lip, cowl lip)* — Le bord d'attaque de l'entrée d'air. Son rayon interne décide
si l'écoulement reste collé quand il doit tourner pour entrer.
→ Bec de 10 mm, **cloche interne de 3 mm** — trop mince pour le débordement à 104 m/s.

**Rapport de captation** *(mass-flow ratio, MFR)* — Sans unité : `A_capture / A_bouche`. La
fraction de la bouche réellement utilisée. Inférieur à 1 = l'air excédentaire contourne la
lèvre. *(§10)*
→ 0,74 à 50 m/s, **0,40 à 104 m/s**.

**Débordement** *(spillage)* — L'air qui arrive devant la bouche mais la contourne. Il charge
la lèvre et peut la faire décoller à l'intérieur.
→ **21,5 cm² sur 34,1** débordent à 104 m/s. C'est la cause de toute la distorsion.

**Face compresseur** *(compressor face, AIP — aerodynamic interface plane)* — Le plan
d'entrée de la roue du compresseur. C'est là que se jugent la pression totale, la distorsion
et la giration.
→ Ø82 mm à x 1 375.

**Distorsion, DC60** *(distortion)* — Sans unité. La non-uniformité de pression totale à la
face compresseur : on prend le secteur de 60° le plus pauvre et on rapporte son déficit à la
pression dynamique locale. Elle mange la **marge de pompage**. *(§10)*
→ **0,092 à 50 m/s, 0,229 à 104 m/s.** Seuil de risque 0,30.

**Giration** *(swirl)* — En degrés. L'angle de rotation de l'air à la face compresseur. Une
giration forte désadapte les aubes.
→ Moyenne **3,4 à 4,1°** (bonne), pic 24° dans les cœurs tourbillonnaires (sans conséquence
mesurable).

**Pompage** *(surge)* — Le décrochage du compresseur : le débit s'inverse brutalement et le
moteur peut s'éteindre. C'est le risque que la distorsion augmente.

**Marge de pompage** *(surge margin)* — La réserve avant le pompage. **Elle est minimale à
pleine puissance** — d'où la règle : distorsion élevée + plein gaz est la combinaison à
éviter.

**Tuyère** *(nozzle)* — Le conduit de sortie qui accélère les gaz. *Directe* = un simple
tube ; *éjecteur* = un tube plus large qui entraîne de l'air secondaire pour diluer et
refroidir le jet.
→ **Tuyère directe** Ø52 → Ø53, qui a rapporté 21 N par rapport à l'éjecteur.

**Culot** *(base)* — L'arrière plat de l'avion, autour de la tuyère. Une zone de dépression
qui coûte de la traînée.
→ Annulaire de culot **72,6 cm²**, par où sort l'air de baie.

**Ouïe** *(vent, louver)* — Une ouverture qui admet de l'air de refroidissement dans le
compartiment moteur.
→ Trois ouïes, **22,6 cm²** de bouche, débit 0,112 à 0,127 kg/s.

**Écope** *(scoop)* — Une petite hotte au-dessus d'une ouïe, qui capte l'air hors de la
couche limite.
→ Hottes de 14 mm, dos à 9°.

**UAT** *(header tank, surge tank)* — Un petit réservoir tampon entre le réservoir principal
et le moteur, qui garantit l'alimentation en manœuvre même si le principal désamorce.
→ Dorsal, 60 g, x 1 265-1 360.

### 3.6 Structure

**Longeron** *(spar)* — La poutre principale de l'aile, qui court de l'emplanture au saumon
et reprend **toute la flexion**. C'est la pièce qui empêche l'aile de se replier.
→ **En flèche**, de (y 110, x 1 150) à (y 700, x 1 666). Un longeron droit aurait quitté
l'aile au-delà de y 420.

**Semelle de longeron** *(spar cap, flange)* — Les deux bandes de fibres, en haut et en bas
du longeron, qui travaillent l'une en traction et l'autre en compression. **C'est là que
passe la flexion.** *(§12)*
→ 7,5 à 15 mm² de section ; il n'en faudrait que 5,3 mm² pour la résistance.

**Âme** *(web, shear web)* — Le voile vertical qui relie les deux semelles et transmet le
cisaillement.

**Nervure** *(rib)* — Une pièce transversale qui donne au profil sa forme et empêche la peau
de flamber.

**Cadre** *(frame, former, bulkhead)* — L'équivalent de la nervure pour le fuselage : un
anneau qui tient la section.
→ F1, F2, F3, F5 (x 1 587), F6 (x 1 760).

**Pare-feu** *(firewall)* — Le cadre qui isole le compartiment moteur du reste.
→ x 1 368.

**Caisson de torsion** *(torsion box, torque box)* — Le tube fermé formé par les deux
longerons et les deux peaux. **Un tube fermé est énormément plus rigide en torsion qu'un
profil ouvert** — d'un facteur mille, typiquement. *(§12)*
→ De 27,5 % à 78 % de corde. `GJ` = 37 000 N·m² à l'emplanture.

**Clé d'aile** *(wing joiner)* — Un tube ou une lame traversant le fuselage pour relier les
deux demi-ailes et faire passer le moment de flexion de l'une à l'autre.
→ **Impossible ici** : les conduits d'air occupent l'axe à chaque station de longeron. Le
moment passe par un **caisson central** boulonné à la place.

**Peau** *(skin)* — Le revêtement. Il donne la forme, reprend la torsion, et participe à la
flexion.

**Drapage, stratifié** *(lay-up, laminate)* — L'empilement de plis de fibre qui constitue une
pièce composite. Dire « le drapage », c'est dire combien de plis, dans quelle orientation, et
dans quel ordre.
→ **Drapage mixte** : 2 plis par face jusqu'à y 340, 1 pli au-delà.

**Pli** *(ply)* — Une couche de tissu ou de fibre. Son orientation décide de ce qu'il
reprend : **0/90° pour la flexion, ±45° pour la torsion et le cisaillement.**

**Unidirectionnel, UD** *(unidirectional)* — Des fibres toutes parallèles. Très rigide dans
leur sens, presque rien en travers. Utilisé pour les semelles.
→ `E` = 135 GPa dans le sens des fibres.

**Âme de sandwich** *(core)* — Une mousse ou un nid d'abeille entre deux peaux fines. Elle
les écarte, ce qui multiplie la rigidité locale pour un poids négligeable, et empêche la peau
de flamber.
→ Mousse Rohacell 51, 2 à 3 mm, 52 kg/m³.

**Charge limite / charge ultime** *(limit load / ultimate load)* — La charge limite est la
plus forte attendue en service : la structure doit l'encaisser **sans déformation
permanente**. L'ultime est la limite multipliée par un coefficient de sécurité : la structure
doit la tenir **sans rompre**, même déformée. *(§12)*
→ **1 000 N limite, 2 250 N ultime** (coefficient 2,25).

**Facteur de charge** *(load factor)* — `n`, exprimé en « g ». Le rapport portance sur poids.
n = 4 signifie que tout pèse quatre fois plus lourd. *(§9)*
→ La même charge de 1 000 N donne **10,3 g à vide et 7,7 g pleines** : le facteur de charge
dépend de la masse.

**Flexion / torsion / cisaillement** *(bending / torsion / shear)* — Les trois façons de
charger une poutre : la plier, la vriller, la cisailler.

**Flux de cisaillement** *(shear flow)* — `q`, en N/mm. L'effort de cisaillement par unité de
longueur de paroi : la grandeur naturelle pour une peau mince. *(§12)*
→ 3,5 N/mm à l'emplanture, soit 7 MPa dans une peau de 0,5 mm pour 80 admissibles.

**Flambage** *(buckling)* — L'effondrement brutal d'une pièce mince en compression, bien
avant sa limite en contrainte. C'est lui, et non la résistance, qui fixe l'épaisseur d'une
peau.

**Raideur de flexion / de torsion** *(bending / torsional stiffness)* — `EI` et `GJ`, en
N·m². Combien il faut d'effort pour plier ou vriller d'un angle donné. **Ce sont elles qui
décident du flottement**, pas la résistance.

**Pelage** *(peel)* — Le mode de rupture où un joint collé s'ouvre par le bord, les deux
pièces se séparant comme on décolle un adhésif. **C'est le mode où une colle époxy est la
plus faible**, et c'est pourquoi on ne reprend jamais un moment d'encastrement par un joint
collé à plat : on fait travailler des fibres continues à la place.
→ C'est l'argument qui a écarté le joint en bout au pied de dérive.

**Allègement d'inertie** *(inertia relief)* — Le poids de l'aile elle-même et de son
carburant s'oppose à la portance et **réduit** le moment d'emplanture. Conséquence
contre-intuitive : c'est l'avion **léger** qui dimensionne.
→ Le carburant d'aile retire **22 %** du moment d'emplanture.

**Répartition de Schrenk** *(Schrenk distribution)* — Une méthode classique pour estimer la
répartition de portance le long de l'envergure : la moyenne entre la forme en plan réelle et
une ellipse de même aire. Simple et étonnamment fidèle. *(§12)*

**Train rentrant** *(retractable landing gear, retract)* — Le train escamotable.
→ **421 N par jambe principale** au cas dimensionnant.

### 3.7 Aéroélasticité et thermique

**Aéroélasticité** *(aeroelasticity)* — Tout ce qui naît du couplage entre la déformation de
la structure et les forces aérodynamiques. Une aile qui se vrille change sa portance, ce qui
change son vrillage.

**Flottement** *(flutter)* — Une vibration auto-entretenue : deux modes de la structure —
typiquement la flexion et la torsion — se synchronisent et puisent de l'énergie dans
l'écoulement. **Au-delà de la vitesse critique, l'amplitude croît jusqu'à la rupture en
quelques secondes**, sans avertissement. *(§13)*
→ Vitesse critique **491 m/s** au pire cas, contre 103 m/s de vitesse maximale.

**Divergence** *(divergence)* — L'aile se vrille sous la portance, ce qui augmente la
portance, qui augmente le vrillage… jusqu'à rupture. Statique, contrairement au flottement.
→ Sans objet : la **flèche arrière** vrille l'aile à piquer, donc dans le sens stabilisant.

**Axe élastique, centre de cisaillement** *(elastic axis, shear centre)* — La ligne selon
laquelle une force appliquée fait fléchir l'aile **sans la vriller**. Sa position par rapport
au centre de gravité des sections décide du flottement.
→ Entre 28 et 50 % de corde selon l'hypothèse — et le résultat ne varie que de 11 %.

**Fréquence réduite** *(reduced frequency)* — `k = ωb/V`, sans unité. Mesure à quel point
l'écoulement a « le temps » de s'adapter au mouvement. Petit k = quasi-stationnaire, grand k
= fortement instationnaire. **Le `b` est ici la demi-corde de la section, 0,193 m.**

**Rapport de masse** *(mass ratio)* — `μ = m/(πρb²)`, sans unité. Combien l'aile est lourde
par rapport à l'air qu'elle déplace. Un μ faible rend le flottement plus probable.
→ 5,6 ici, ce qui est faible — mais compensé par des fréquences très élevées.

**Compliance** *(compliance)* — L'inverse de la raideur. Un circuit de commande compliant
laisse la gouverne reculer sous la charge aérodynamique. *(§13)*
→ **23 % d'autorité d'elevon perdue** à 104 m/s avec un servo mou.

**Conduction / convection / rayonnement** *(conduction / convection / radiation)* — Les trois
modes de transfert de chaleur : par contact dans la matière, par un fluide en mouvement, et
par ondes électromagnétiques. **Le rayonnement ne voit pas l'air** : c'est pourquoi
augmenter la ventilation ne protège pas une pièce qui fait face à une paroi chaude.

**Coefficient d'échange** *(heat transfer coefficient)* — `h`, en W/m²·K. Combien de watts
passent par m² et par degré d'écart. Il résume toute la convection. *(§11)*
→ **440 ± 50 W/m²·K** côté gaz dans le tube, 44 côté baie.

**Nombre de Nusselt / de Prandtl / de Stanton** — Trois nombres sans dimension de la
thermique. `Nu` = l'échange rapporté à la pure conduction ; `Pr` = le rapport entre diffusion
de quantité de mouvement et diffusion de chaleur (0,72 pour l'air) ; `St` = l'échange
rapporté au flux d'enthalpie. *(§11)*

**Émissivité** *(emissivity)* — `ε` (epsilon), de 0 à 1. L'aptitude d'une surface à rayonner
— et symétriquement à absorber. 1 = corps noir, 0,05 = aluminium poli. *(§11)*
→ Un seul écran d'aluminium divise le couplage radiatif **par 23**.

**Écran thermique** *(heat shield)* — Une paroi intercalée qui intercepte le rayonnement.
→ Écran céramique Ø104 autour de la turbine, plus un garnissage réfléchissant de la baie
arrière.

**Température de récupération** *(recovery temperature)* — `Tr`, en K. Ce que lit une paroi
parfaitement isolée léchée par un gaz rapide : plus que la statique, moins que la totale.
**C'est le plafond physique de la température de paroi.** *(§11)*
→ 742 °C, contre 702 mesurés.

**Paroi adiabatique** *(adiabatic wall)* — Une condition de calcul où aucune chaleur ne
traverse la paroi. Elle donne les conditions **côté gaz**, mais pas la puissance à évacuer :
il faut la calculer séparément.

**Dilatation thermique** *(thermal expansion)* — `α`, en 1/K. L'allongement relatif par
degré. Ignorer la dilatation d'une pièce chaude bridée aux deux bouts, c'est la faire flamber
ou arracher ses fixations. *(§11)*
→ Le tube de poussée s'allonge de **2,75 mm** : il n'a donc qu'un seul plan d'appui.

**Température de transition vitreuse, Tg** *(glass transition temperature)* — La température
à laquelle une résine époxy se ramollit et perd sa rigidité. **C'est elle, et non la fusion,
qui limite un composite.**
→ 100 à 130 °C pour un époxy courant. D'où toute l'attention portée au rayonnement du tube.

### 3.8 Le vocabulaire du calcul

**CFD** *(computational fluid dynamics)* — La simulation numérique d'écoulement. On découpe
le volume d'air en millions de petites cellules et on y résout les équations du mouvement.
→ Logiciel utilisé : **OpenFOAM**, libre.

**RANS** *(Reynolds-averaged Navier-Stokes)* — La famille de méthodes employée ici : on
résout l'écoulement **moyen** et on modélise la turbulence au lieu de la calculer. Rapide,
mais aveugle aux phénomènes réellement instationnaires.
→ C'est pourquoi un DC60 qui refuse de se stabiliser signale un décollement que la méthode ne
sait pas représenter.

**Maillage** *(mesh, grid)* — Le découpage du volume en cellules. Sa finesse décide de la
précision et du temps de calcul.

**Itération et convergence** *(iteration, convergence)* — Le calcul progresse par
approximations successives. Il a **convergé** quand les grandeurs ne bougent plus. Un calcul
arrêté « au plafond d'itérations » n'a pas forcément convergé.
→ Les cas à 104 m/s ont tourné 1 500 à 2 000 itérations ; les efforts globaux sont stables à
±0,3 N, la face compresseur non.

**Champ** *(field)* — L'ensemble des valeurs d'une grandeur en tout point du maillage à un
instant donné. « Le dernier champ » = la dernière itération ; « le champ moyen » = la moyenne
sur les N dernières.

**Patch et condition limite** *(patch, boundary condition)* — Un patch est une surface nommée
du modèle ; la condition limite dit ce qui s'y passe. Les deux patches clés ici sont
`engine_face` (sortie à débit imposé, qui simule l'aspiration) et `jet_inlet` (entrée à
vitesse et température imposées, qui simule l'éjection).

**Post-traitement** *(post-processing)* — L'extraction des grandeurs utiles depuis les champs
bruts : efforts, moments, débits, DC60. **C'est là que se fixe le point de réduction des
moments**, et c'est là qu'un défaut de méthode produit des chiffres faux sans que rien ne
l'annonce.

**Voxel et voxélisation** *(voxel, voxelisation)* — Un voxel est un cube élémentaire de
l'espace. Voxéliser un modèle, c'est le remplir de cubes pour détecter mécaniquement les
interférences entre pièces.
→ Pas de **4 mm** pour le contrôle d'implantation : **52 éléments, 313 009 voxels**, zéro
interférence non déclarée.

**STL et STEP** — Deux formats d'échange de géométrie. STL décrit une surface par des
triangles (bon pour le calcul, mauvais pour la CAO) ; STEP décrit les surfaces exactes (bon
pour la CAO).

### 3.9 Le jargon propre à ce projet

**Révision** — Une version figée de la géométrie, désignée par une lettre pendant la mise au
point : rev D, E, G, H, I, puis J. **La révision J est l'avion définitif, et porte désormais
son nom : le Phoenix.** Les lettres antérieures restent telles quelles dans les notes de
campagne et dans `archives/`, qui racontent comment on y est arrivé. **PhoenixE** désigne la
même géométrie avec les elevons braqués.
→ **Le Phoenix est la version finale**, gelée.

**Cas** et **série** — Un *cas* est un point de calcul (une incidence, un dérapage, une
vitesse). Une *série* est un lot de cas lancés ensemble.

**Réservoir-selle, ou « la selle »** — Le réservoir principal, qui enjambe le conduit d'air
en forme de selle de cheval.
→ 1,67 L utiles, soit **3,1 minutes** de vol à lui seul.

**Cellules de bord d'attaque, ou « les cellules »** — Les réservoirs souples logés dans le
bord d'attaque de l'aile, entre le bec et le longeron.
→ 4,09 L, de y 118 à y 340.

**Baie** — Le compartiment moteur, entre le pare-feu et le culot. Ventilé par les ouïes.

**Drapage D1 / D2 / mixte** — Les trois drapages comparés. D1 = minimum (1 pli par face,
âme de 2 mm) ; D2 = standard (2 plis, âme de 3 mm) ; **mixte** = D2 jusqu'à y 340 et D1
au-delà, qui est le drapage retenu.

**Point de réduction** — Le point où le calcul exprime les moments : ici x 1 191,5 mm,
hérité de la révision D et **jamais mis à jour**. D'où la nécessité de transporter. *(§7)*

**Placard** — Le document d'une page listant les limitations de vol, à coller dans la caisse
de transport. Terme d'aviation, de l'anglais *placard*.

---

## 4. Unités, conversions et pièges

| | |
|---|---|
| 1 m/s | 3,6 km/h |
| 100 km/h | 27,78 m/s |
| 1 N | 0,102 kgf ; 1 kgf = 9,80665 N |
| **1 kg·cm** (couple de servo) | **0,0981 N·m** — 40 kg·cm = 3,92 N·m |
| 1 bar | 100 000 Pa |
| 1 dm² | 100 cm² = 0,01 m² |
| 1 L | 1 000 cm³ |
| °C → K | K = °C + 273,15 |
| 1 rad | 57,2958° |
| 1 kg·m² | 10⁷ g·cm² |

**Unités composées qu'on croise dans le dossier :** `N·m²` pour les raideurs EI et GJ ;
`W/m²·K` pour les coefficients d'échange ; `kg·m²` pour les inerties ; `Pa·s` pour la
viscosité ; `1/rad` pour les dérivées de stabilité.

**Quatre pièges rencontrés en vrai dans ce projet :**

1. **Les dérivées se donnent par degré ou par radian** — facteur 57,2958. `Clβ = −0,00021/°`
   est le même que `−0,0120/rad`. Les calculs de modes exigent les radians.
2. **Le modèle d'implantation travaille en mm, kg et N.** Dans ce système `ω² = (K/M)×1000` :
   oublier le facteur donne des fréquences fausses d'un facteur √1000 ≈ 31,6. Erreur
   réellement commise, et corrigée, dans le calcul de flottement.
3. **L'inertie linéique est en kg·m, pas kg·m²** : c'est une inertie divisée par une longueur.
4. **Plusieurs symboles désignent deux choses** selon le chapitre. La liste complète est au
   **§18.2** — c'est la page à consulter avant de recopier une formule d'un chapitre à
   l'autre.

---

## 5. Grandeurs de référence du projet

Un coefficient n'a de sens qu'avec les grandeurs auxquelles il se rapporte. **Celles-ci sont
fixes pour tout le dossier.**

| symbole | nom | valeur | ce qu'il sert |
|---|---|---|---|
| `S` | surface de référence | **0,878 m²** | dénominateur de tous les coefficients d'effort |
| `b` | envergure | **1,400 m** | dénominateur du roulis et du lacet |
| `c` | corde aérodynamique moyenne | **0,7196 m** | dénominateur du tangage |
| `xref` | point de réduction OpenFOAM | **1,1915 m** | là où le calcul donne les moments |
| `xcg` | centre de gravité réel | **1,2564 m** | là où les moments ont un sens physique |
| `zcg` | hauteur du centre de gravité | **−0,0106 m** | le transport en z de `Clβ` |
| `xF` | foyer | **1,3066 m** | mesuré, ajusté sur 0-12° |
| `ρ` | masse volumique de l'air | **1,225 kg/m³** | atmosphère standard, niveau de la mer |

> **MAC d'une aile trapézoïdale**
> `c = (2/3)·c_emplanture·(1 + λ + λ²)/(1 + λ)`, avec `λ = c_saumon / c_emplanture`

---

## 6. Coefficients aérodynamiques

### 6.1 Définitions

> `q = ½ · ρ · V²` **[Pa]**

ρ en kg/m³, V en m/s. **Toute** force aérodynamique est proportionnelle à q.

> `Cz = L/(q·S)` · `Cx = D/(q·S)` · `Cy = Y/(q·S)` **[sans unité]**

> `Cm = M/(q·S·c)` · `Cl = L_roulis/(q·S·b)` · `Cn = N/(q·S·b)`

Noter que **le tangage se rapporte à la corde, le roulis et le lacet à l'envergure**.

> `CN = Cz·cos α + Cx·sin α`      `finesse = Cz / Cx`

### 6.2 Dérivées de stabilité et leur portée dans ce projet

| dérivée | ce qu'elle mesure | valeur | ce qu'elle décide ici |
|---|---|---|---|
| `Czα` | portance par radian d'incidence | +2,98 /rad | la pente de la polaire |
| `Cmα` | moment par radian d'incidence | −0,18 /rad | la stabilité en tangage |
| `Clβ` | roulis créé par le dérapage | −0,012 à −0,061 /rad | l'anhédral, et le balancement d'aile |
| `Cnβ` | lacet créé par le dérapage | +0,166 à +0,111 /rad | **le critère d'amortissement : c'est son effondrement à forte incidence qui impose l'approche à 1,4 Vs** |
| `Cyβ` | effort latéral en dérapage | −0,693 /rad | les charges de dérive et les transports de moment |
| `Clp` | amortissement en roulis | −0,22 *(calibré)* | la vivacité en roulis |
| `Cnr` | amortissement en lacet | −0,10 *(calibré)* | **l'amortissement du roulis hollandais, donc le gyro** |
| `Cmq` | amortissement en tangage | −1,20 *(estimé)* | l'oscillation d'incidence — sans enjeu, la marge est énorme |
| `Cmδ` | efficacité de l'elevon | +0,0084 /° | le braquage d'équilibre |
| `Czδ` | portance perdue par degré d'elevon | −0,0219 /° | les 18 % de portance que coûte le trim |
| `Chδ` | moment de charnière | ≈ −0,5 /rad | le couple **et la raideur** des servos |

> **La chute de `Cnβ` n'est pas linéaire** — et c'est tout l'enjeu. Elle vaut **−0,0011 par
> degré d'incidence de 3 à 8°**, puis **−0,0082 par degré de 8 à 14°**, soit sept fois plus
> raide. Interpoler linéairement entre les deux bornes +0,166 et +0,111 sous-estime donc la
> dégradation au-delà de 8°, qui est exactement le domaine d'approche. Au-delà de 14° la loi
> est **extrapolée** : le comportement en lacet au décrochage est inconnu.

Les dérivées en vitesse de rotation (`p`, `q`, `r`) sont adimensionnées par un facteur de
temps : `p·b/(2V)` en roulis et lacet, `q·c/(2V)` en tangage.

---

## 7. Transport des moments — la formule la plus utilisée du dossier

Un moment n'a de sens qu'avec le point où on le calcule. OpenFOAM calcule à x 1 191,5 mm, le
centre de gravité réel est à 1 256,4 mm : **tous les Cm bruts doivent être transportés.**

> `Cm(x) = Cm(xref) + CN · (x − xref) / c`
> ici : **ΔCm = +0,0902 · CN**

> `Cn(x) = Cn(xref) + Cyβ · (x − xref) / b`
> `Cl(z) = Cl(0) + Cyβ · zcg / b`

**Trois pièges rencontrés en vrai :**

1. **Reculer le point de réduction change la marge statique** de exactement `Δx/c`. Entre
   1 191,5 et 1 256,4 cela fait **9,02 % de MAC** — ce n'est pas un détail, c'est plus que la
   marge elle-même.
2. **`Cmδ` n'est pas invariant.** L'elevon change aussi la portance, donc le terme de
   transport ne s'élimine pas entre deux calculs : Cmδ passe de +0,0104 au point de
   post-traitement à **+0,0084** au CG, soit 20 % d'écart.
3. **`Clβ` doit être transporté en z.** Le CG est 10,6 mm sous l'axe de calcul, ce qui le rend
   **plus négatif de 0,0053** — une correction qui n'avait jamais été appliquée. Elle fait
   passer `Clβ` à portance nulle de +0,0015/rad brut, soit zéro, à **−0,0038**.

---

## 8. Foyer, marge statique, équilibrage

> `xF = xref − c · (dCm/dα) / (dCN/dα)` **[m]**

Le foyer est **indépendant du point de réduction** : c'est une propriété de la forme.
→ **1 306,6 mm**, ajusté sur 0-12°. Le foyer *local* par segment vaut 1 306 (0-12°), 1 299
(12-18°) et **1 218 mm** (18-21°). Ce recul brutal est le cabrage, et c'est lui qui fixe le
plafond de 18°.

> `SM = (xF − xcg) / c` **[% de MAC]**

→ **6,97 %**. Plancher 5 %, atteint à xcg = 1 270,6 mm, soit **14,2 mm de course**.

> `δ = − Cm(xcg) / Cmδ` **[°]**
> `Cz_équilibré = Cz_propre + Czδ · δ`
> `ΔCx_trim = k · δ²`, avec **k = 9,2·10⁻⁵** ici

**La traînée de trim croît comme le carré du braquage.** C'est pourquoi les 7,9 N mesurés à
8° ne valent que 2,2 N au braquage d'équilibre de 4,2° : le rapport est (8/4,2)² = 3,6.

---

## 9. Performances

> `Vs = √( 2·m·g / (ρ·S·Cz_max) )` **[m/s]**

On utilise le `Cz_max` **équilibré**, pas le propre : 0,725 et non 0,871, d'où 57 km/h et
non 52.

> `n = Cz·q·S / (m·g)` **[en « g »]**      `R = V² / ( g·√(n² − 1) )` **[m]**

**Virage soutenu** : celui que la poussée permet de tenir indéfiniment, c'est-à-dire tel que
la traînée totale — traînée de trim comprise — ne dépasse pas la poussée installée.
→ **4,01 g et 34 m à 130 km/h**, cellules vides.

> `charge alaire = m/S` **[g/dm²]**      `T/W = F_installée/(m·g)`

T/W > 1 signifie montée verticale possible. → 1,15 cellules vides, 0,86 pleines.

---

## 10. Propulsion et entrée d'air

> `F_brute = ṁ_jet · V_jet`
> `traînée de captation = ṁ_air · V∞`
> `F_installée = F_brute − captation − traînée interne`

→ À 104 m/s : 137,1 − 33,5 − 24 = **79,6 N**.

> `T_statique = T_totale − V²/(2·cp)` **[K]**
> `ρ = p/(R·T)`, avec R = 287 J/kg·K
> `Mach = V / √(γ·R·T_statique)`, γ ≈ 1,33 pour les gaz brûlés

> `A_capture = ṁ / (ρ·V∞)` **[m²]**      `rapport de captation = A_capture / A_bouche`

→ 0,74 à 50 m/s, **0,40 à 104 m/s**. **Ce que ça change** : 63 % de la bouche déborde, le
filet doit tourner d'une cinquantaine de degrés autour d'un bord de 1 mm, et il décolle.

> `DC60 = ( pt_moyen − pt_min sur 60° ) / q_face`

→ **Seuil de risque 0,30.** Mesuré 0,089 à 50 m/s, 0,229 à 104 m/s. **Ce que ça change** :
le domaine de manœuvre est propre, mais le palier plein gaz au point rapide est la case à
éviter, puisque c'est là que la marge de pompage est minimale.

---

## 11. Thermique

### 11.1 Convection

> `Re = ρ·V·D / μ` **[sans unité]** — nombre de Reynolds
> `Nu = 0,023 · Re^0,8 · Pr^0,4` **(Dittus-Boelter)**
> `h = Nu · k / D` **[W/m²·K]**

Pr ≈ 0,72 pour l'air, `k` = conductivité du fluide. *(L'exposant 0,4 vaut pour un fluide
chauffé, 0,3 pour un fluide refroidi ; ici le gaz est refroidi, l'écart est de 3 % —
inférieur à l'incertitude.)*

> `St = h / (ρ·V·cp)` et `St ≈ Cf/2` **(analogie de Reynolds)**

L'échange thermique et le frottement viennent du même mécanisme turbulent. **Ce que ça
change** : on peut déduire `h` d'un frottement **mesuré**, ce qui a permis de confirmer les
440 W/m²·K à partir des 9 N relevés sur le tube — trois méthodes indépendantes à ±11 %.

### 11.2 Rayonnement

> `q = ε·σ·(T1⁴ − T2⁴)` **[W/m²]**, σ = 5,670·10⁻⁸ W/m²·K⁴
> `h_ray = ε·σ·(T1² + T2²)·(T1 + T2)` **[W/m²·K]**

**Les températures sont en kelvins** — c'est l'erreur classique.

> couplage direct : `1/(1/ε1 + 1/ε2 − 1)`
> avec un écran : `1/[(1/ε1 + 1/εe − 1) + (1/εe + 1/ε2 − 1)]`

**Ce que ça change** : un seul écran d'aluminium divise le couplage par **23** vis-à-vis
d'une surface mate. C'est 35 g, contre une impossibilité physique si l'on avait voulu
refroidir le tube par l'air.

### 11.3 Bilans

> `Q = ṁ · cp · ΔT` **[W]**

Avec cp = 1 005 J/kg·K, 0,127 kg/s porte **128 W par kelvin**. → 2,9 kW ne chauffent l'air de
baie que de 23 K.

> `Tr = T_statique + r·(T_totale − T_statique)`, `r = Pr^(1/3) ≈ 0,90`
> `ΔL = α · L · ΔT` **[m]**

→ **La valeur retenue pour le tube de poussée est 2,75 mm** : 390 mm d'inox à 423 °C de
température moyenne de paroi. La formule est très sensible à cette moyenne — la même pièce
donnerait 3,1 mm si l'on prenait 483 °C, et 1,5 mm en titane, dont le coefficient de
dilatation est deux fois plus faible. **C'est la moyenne de paroi qu'il faut citer avec le
résultat**, jamais le résultat seul.

---

## 12. Structure

> `charge ultime = charge limite × coefficient de sécurité`
> `n_limite = charge limite / (m·g)`

→ 1 000 N × 2,25 = **2 250 N**, soit 10,3 g cellules vides et 7,7 g pleines. **Ce que ça
change** : le même avion n'a pas le même facteur de charge selon sa masse — le placard doit
donc donner trois valeurs, pas une.

> **Schrenk** : `c_eff(y) = ½ · [ c(y) + (4S/πb)·√(1 − (2y/b)²) ]`

> `σ = M / (A_semelle · h)` **[Pa]**      `EI = Σ Ei · Ai · zi²` **[N·m²]**

La raideur de flexion croît comme le **carré** de la hauteur : un longeron placé là où le
profil est épais vaut mieux qu'un longeron plus massif ailleurs.

> **Bredt** : `GJ = 4·Am² / ∮(ds/(G·t))` **[N·m²]**      `q = T / (2·Am)` **[N/m]**

`Am` = aire **enfermée** par la ligne moyenne des parois. La raideur croît comme le **carré
de l'aire enfermée** : un caisson large et profond est intrinsèquement rigide, et c'est
pourquoi 76 mm de hauteur suffisent ici à donner 37 000 N·m².

> `f1 = (1,8751)²/(2π) · √( EI/(m·L⁴) )` **[Hz]**

Noter le `L⁴` : **une aile courte est extrêmement rigide.** C'est ce qui explique les 150 Hz
de cette aile et, en bout de chaîne, l'absence totale de problème de flottement.

### Encastrement d'une dérive ou d'un empennage

> couple d'appui sur la profondeur encastrée : `H = M / h_e` **[N]**
> arrachement au congé de raccord : `p = q / R` **[Pa]**, `q` = ligne de traction en N/mm

**Ce que ça change** : un moment d'encastrement ne se reprend pas par une colle en bout, qui
travaillerait en **pelage** (§3.6), mais par un **couple d'appui** sur la hauteur encastrée.
Le `p = q/R` dit ensuite que c'est le **rayon du congé** qui fixe la marge : à R 8 mm elle
vaut 7, à R 3 mm elle tombe à 2,6 pour le même effort. → 61,1 N·m ultime au pied de dérive,
`h_e` ≥ 100 mm, R ≥ 8 mm.

---

## 13. Aéroélasticité

> **Le `b` de ce chapitre n'est pas l'envergure.** C'est la **demi-corde de la section
> représentative** retenue pour le calcul de flottement, soit **0,193 m** — ni les 1,400 m
> d'envergure, ni les 0,360 m de demi-MAC. Confondre les trois fausse tous les paramètres
> réduits ci-dessous.

| symbole | nom | définition | valeur ici |
|---|---|---|---|
| `b` | demi-corde de la section représentative | — | **0,193 m** |
| `k` | fréquence réduite | ω·b/V | 0,01 à 4 |
| `μ` | rapport de masse | m/(π·ρ·b²) | 5,6 |
| `rα²` | rayon de giration réduit | Iα/(m·b²) | 0,40 |
| `xα` | décalage CG – axe élastique | (xcg − xae)/b | **+0,27** |
| `a` | position de l'axe élastique | (xae − c/2)/b | −0,30 |
| `σ` | rapport de fréquences | ω_flexion/ω_torsion | 0,44 |

**`xα` positif** signifie que le centre de gravité de la section est **derrière** l'axe
élastique — la configuration qui favorise le flottement. On y remédie normalement en
équilibrant la gouverne en masse, ce qui est **impossible sur un elevon à charnière en bord
de fuite** : d'où le recours à la raideur et au contrôle du jeu.

> **Fonction de Theodorsen**, approximation de Jones
> `C(k) ≈ 1 − 0,165/(1 − 0,0455i/k) − 0,335/(1 − 0,3i/k)`

Elle décrit le **retard** de la portance derrière le mouvement. Sans ce retard il n'y a pas
de flottement : c'est le cœur du calcul.

La **méthode k** résout le déterminant de flottement pour une série de fréquences réduites et
cherche l'amortissement artificiel `g = 0`. → **491 m/s** au pire cas.

> `δ_obtenu = δ_commandé / (1 + K_aéro/K_servo)`
> `K_aéro = |Chδ| · q · S_gouverne · c_gouverne` **[N·m/rad]**

**Ce que ça change** : avec un servo mou, 23 % du braquage commandé est mangé par
l'élasticité du circuit à 104 m/s. **Les servos se choisissent sur leur raideur autant que
sur leur couple** — ce qui ne figurait dans aucun cahier des charges avant ce calcul.

---

## 14. Dynamique du vol

### 14.1 Modèle latéral à quatre états

États : `β` dérapage, `p` vitesse de roulis, `r` vitesse de lacet, `φ` inclinaison.

> `β̇ = (Yβ/(m·V))·β − r + (g/V)·φ`
> `ṗ = L'β·β + L'p·p + L'r·r`
> `ṙ = N'β·β + N'p·p + N'r·r`
> `φ̇ = p`

Les dérivées **primées** tiennent compte du produit d'inertie `Ixz`, qui couple roulis et
lacet :

> `L' = (L + (Ixz/Izz)·N) / (Ixx·(1 − Ixz²/(Ixx·Izz)))`
> `N' = (N + (Ixz/Ixx)·L) / (Izz·(1 − Ixz²/(Ixx·Izz)))`

Les **valeurs propres** `λ` de la matrice 4×4 donnent les trois modes : une paire complexe —
le roulis hollandais — et deux réelles, le mode spiral et l'amortissement en roulis.

### 14.2 Lecture des modes

| grandeur | formule | ce qu'elle dit |
|---|---|---|
| pulsation propre | `ωn` = module de λ | la rapidité du mode |
| **taux d'amortissement** | `ζ = −Re(λ) / ωn` | **critère ≥ 0,08** |
| demi-amplitude | `t½ = ln2 / Re(λ)` en valeur absolue | temps pour que l'oscillation diminue de moitié |
| temps de doublement | `T2 = ln2 / Re(λ)` si Re > 0 | mode divergent — ici le spiral |
| rapport roulis-dérapage | `φ/β` en module | **> 1 = balancement d'aile visible** |
| constante de roulis | `τ = 1 / Re(λ)` en valeur absolue | la vivacité en roulis |

### 14.3 Oscillation d'incidence

> `ωsp ≈ √(−Mα)`, avec `Mα = q·S·c·Cmα/Iyy`
> `2·ζ·ωsp ≈ −( Mq + Zα/(m·V) )`

→ 0,84 à 2,13 Hz, ζ de 0,41 à 0,62. Très sain.

---

## 15. Inerties

> `I = Σ mi·di²` **[kg·m²]**      **Huygens** : `I = I_cg + m·d²`
> `rayon de giration : kgir = √(I/m)` **[m]**

`Ixx` = inertie de **roulis** (bras = distance à l'axe longitudinal, donc surtout
l'envergure), `Iyy` = **tangage**, `Izz` = **lacet**, `Ixz` = produit d'inertie, qui couple
roulis et lacet.

**Ce que ça change, concrètement** : l'inertie de roulis dépend du **carré** de la distance à
l'axe. Les 301 g économisés par le drapage mixte sont tous au-delà de y 340, donc avec un
grand bras : ils retirent **26 % de Ixx pour 3 % de la masse**. De même, arrêter les cellules
de carburant à y 340 plutôt qu'à y 420 économise 56 % de l'inertie de roulis ajoutée pour
1,8 minute d'autonomie.

→ Valeurs finales, selle pleine : `Ixx` **0,214**, `Iyy` 1,550, `Izz` 1,704, `Ixz` +0,028.
Cellules pleines : 0,378 / 1,615 / 1,926 / +0,035, en kg·m².

---

## 16. Constantes et propriétés utilisées

### Physique

| | |
|---|---|
| `g` | 9,80665 m/s² |
| `ρ` air au niveau de la mer | 1,225 kg/m³ |
| `p_amb` | 101 325 Pa |
| `T_amb` | 288,15 K (15 °C) |
| `R` (air) | 287 J/kg·K |
| `cp` | 1 005 J/kg·K (air) ; 1 150 (gaz brûlés) |
| `Pr` (air) | 0,72 |
| `σ` Stefan-Boltzmann | 5,670·10⁻⁸ W/m²·K⁴ |
| `μ(T)` Sutherland | 1,458·10⁻⁶·T^1,5/(T + 110,4) Pa·s |

### Matériaux

| matériau | E (GPa) | G (GPa) | ρ (kg/m³) | α (10⁻⁶/K) | T max |
|---|---|---|---|---|---|
| carbone UD | 135 | — | 1 550 | ≈ 0 | 120-150 °C |
| tissu carbone 0/90 | 58 | 4,5 | 1 500 | — | 120-150 °C |
| tissu carbone ±45 | 16 | 24 | 1 500 | — | 120-150 °C |
| verre-époxy | 25 | 4 | 1 900 | — | 120 °C |
| mousse Rohacell 51 | 0,07 | 0,019 | 52 | — | 180 °C |
| acier 4130 | 205 | 80 | 7 850 | 12 | — |
| inox 304/321 | 193 | 77 | 7 900 | **17,3** | 870 °C |
| titane | 110 | 44 | 4 500 | **8,6** | 400 °C |
| aluminium | 70 | 26 | 2 700 | 23 | 150 °C |
| kérosène | — | — | 810 | — | — |

**Émissivités** : inox oxydé 0,6 · inox poli 0,15 · **aluminium poli 0,05** · peinture mate
0,9 · composite 0,9.

---

## 17. Comment lire un dépouillement CFD du projet

Un résultat typique :

```
Cas : Phoenix, alpha 0°, 50 m/s
Cx 0,0152   Cz 0,009   Cm −0,009   (moments à x 1 191,5)
Poussée installée 111,3 N   Effort net −90,8 N
DC60 0,092   giration 3,4° / 23,6°   débit ouïes 0,125 kg/s
```

**Se lit ainsi.** À 50 m/s la traînée vaut `Cx·q·S = 0,0152 × 1 531 × 0,878 = 20,4 N` contre
111,3 N de poussée installée, d'où **90,9 N d'excédent** : l'avion accélère franchement. Le
`Cm` de −0,009 est **au point de post-traitement** ; transporté au CG réel il devient
`−0,009 + 0,0902 × 0,009 = −0,008`, toujours piqueur, donc il faudra un peu d'elevon relevé
pour équilibrer. Le DC60 de 0,092 est très bon, pour un seuil de 0,30. Le débit d'ouïes de
0,125 kg/s suffit à évacuer les 2,9 kW de la baie avec 23 K d'échauffement.

**Les trois vérifications réflexes avant d'exploiter un résultat :**

1. **À quel point les moments sont-ils réduits ?** Si c'est 1 191,5, il faut transporter — et
   c'est **9,02 % de MAC** de marge statique en jeu.
2. **Le calcul a-t-il convergé ?** Un écart-type de DC60 de 0,030 sur les dernières
   itérations, comme à 104 m/s, signale un décollement réellement instationnaire : la moyenne
   reste exploitable, l'instantané non.
3. **Quelle masse, quel remplissage ?** Un facteur de charge, une vitesse de décrochage ou un
   rayon de virage n'ont aucun sens sans l'état de remplissage des cellules.

> **Un quatrième réflexe, côté fichiers** : `parametres.py` porte les valeurs par défaut du
> post-traitement, et elles ne sont pas toutes à jour — `x_cg` y vaut 1,2589 m au lieu de
> 1,2564, `z_cg` vaut 0, donc le transport en z de `Clβ` n'est **pas** appliqué par le code,
> et le bloc moteur décrit encore un JetCat P100-RX. Les campagnes surchargent ces valeurs
> par `campagne.py` ; un calcul lancé à la main, non.

---

## 18. Index des symboles

### 18.1 Par ordre alphabétique

| symbole | grandeur | unité | § |
|---|---|---|---|
| `a` | position de l'axe élastique, réduite | — | 13 |
| `A` | allongement | — | 3.1, 5 |
| `Am` | aire enfermée par le caisson | m² | 12 |
| `b` | envergure *(ou demi-corde de section en aéroélasticité)* | m | 5, 13 |
| `c` | corde, corde aérodynamique moyenne | m | 5 |
| `Cf` | coefficient de frottement | — | 11 |
| `Ch`, `Chδ` | moment de charnière et sa dérivée | —, 1/rad | 13 |
| `Cl`, `Cm`, `Cn` | moments de roulis, tangage, lacet | — | 6 |
| `CN` | effort normal | — | 6, 7 |
| `cp` | chaleur massique | J/kg·K | 10, 11 |
| `Cx`, `Cy`, `Cz` | traînée, effort latéral, portance | — | 6 |
| `D` | traînée *(ou diamètre hydraulique)* | N, m | 6, 11 |
| `DC60` | indice de distorsion | — | 10 |
| `E`, `G` | modules d'Young et de cisaillement | Pa | 12, 16 |
| `EI`, `GJ` | raideurs de flexion et de torsion | N·m² | 12 |
| `f1` | première fréquence propre | Hz | 12 |
| `g` | accélération de la pesanteur | m/s² | 9, 16 |
| `h` | coefficient d'échange *(ou hauteur)* | W/m²·K, m | 11, 12 |
| `h_e` | profondeur d'encastrement | m | 12 |
| `Ixx`…`Ixz` | inerties et produit d'inertie | kg·m² | 15 |
| `k` | fréquence réduite *(ou conductivité, ou coefficient de traînée de trim)* | —, W/m·K, — | 13, 11, 8 |
| `L` | portance *(ou moment de roulis, ou longueur)* | N, N·m, m | 6, 12 |
| `M` | moment de tangage *(ou nombre de Mach)* | N·m, — | 6, 10 |
| `ṁ` | débit massique | kg/s | 10 |
| `n` | facteur de charge | « g » | 9, 12 |
| `Nu`, `Pr`, `St`, `Re` | nombres de Nusselt, Prandtl, Stanton, Reynolds | — | 11 |
| `p`, `q`, `r` | vitesses de roulis, tangage, lacet | rad/s | 14 |
| `pt` | pression totale | Pa | 10 |
| `q` | pression dynamique *(ou flux de cisaillement, ou vitesse de tangage)* | Pa, N/m, rad/s | 6, 12, 14 |
| `R` | constante des gaz *(ou rayon de virage, ou rayon de congé)* | J/kg·K, m | 9, 10, 12 |
| `rα²` | rayon de giration réduit | — | 13 |
| `S` | surface de référence | m² | 5 |
| `SM` | marge statique | % de MAC | 8 |
| `T` | température *(ou couple de torsion)* | K, N·m | 11, 12 |
| `t½`, `T2` | demi-amplitude, temps de doublement | s | 14 |
| `V`, `Vs`, `Vmax` | vitesse, de décrochage, maximale | m/s | 9 |
| `xcg`, `xF`, `xref` | centre de gravité, foyer, point de réduction | m | 5, 8 |
| `zcg` | hauteur du centre de gravité | m | 5, 7 |
| `xα` | décalage CG – axe élastique, réduit | — | 13 |
| `α` | incidence *(ou dilatation thermique)* | °, 1/K | 2.2, 11 |
| `β` | dérapage | ° | 2.2 |
| `γ` | rapport des chaleurs massiques | — | 10 |
| `Γ` | dièdre / anhédral | ° | 3.1 |
| `δ` | braquage *(ou épaisseur de couche limite)* | °, m | 2.2, 3.2 |
| `ε` | émissivité | — | 11 |
| `ζ` | taux d'amortissement | — | 14 |
| `λ` | effilement *(ou valeur propre)* | — | 3.1, 14 |
| `Λ` | flèche | ° | 3.1 |
| `μ` | viscosité dynamique *(ou rapport de masse)* | Pa·s, — | 11, 13 |
| `ρ` | masse volumique | kg/m³ | 5, 16 |
| `σ` | contrainte *(ou Stefan-Boltzmann, ou rapport de fréquences)* | Pa, W/m²·K⁴, — | 12, 11, 13 |
| `τ` | contrainte de cisaillement *(ou constante de temps de roulis)* | Pa, s | 12, 14 |
| `φ` | inclinaison | ° | 14 |
| `ω`, `ωn` | pulsation, pulsation propre | rad/s | 14 |

### 18.2 Symboles qui désignent plusieurs choses

La notation aéronautique est historiquement surchargée. **Voici les collisions réelles de ce
dossier — à vérifier avant de recopier une formule d'un chapitre à l'autre :**

| symbole | en aérodynamique / structure | en thermique / aéroélasticité |
|---|---|---|
| `b` | envergure (1,400 m) | **demi-corde de la section représentative** (0,193 m) en §13 |
| `k` | coefficient de traînée de trim (9,2·10⁻⁵) | **fréquence réduite** en §13, **conductivité** en §11 |
| `L` | portance | **moment de roulis**, et **longueur** en §12 |
| `M` | moment de tangage | **nombre de Mach** en §10 |
| `q` | pression dynamique | **flux de cisaillement** en §12, **vitesse de tangage** en §14 |
| `R` | rayon de virage | **constante des gaz** en §10, **rayon de congé** en §12 |
| `T` | couple de torsion | **température** en §11 |
| `α` | incidence | **dilatation thermique** en §11 |
| `δ` | braquage de gouverne | **épaisseur de couche limite** en §3.2 |
| `λ` | effilement | **valeur propre** en §14 |
| `μ` | — | **viscosité** en §11, **rapport de masse** en §13 |
| `σ` | contrainte | **Stefan-Boltzmann** en §11, **rapport de fréquences** en §13 |
| `τ` | cisaillement | **constante de temps de roulis** en §14 |

> La plus dangereuse est **`b`**. Trois longueurs se disputent ce symbole : l'envergure
> (1,400 m), la demi-corde de la section de flottement (**0,193 m**) et la demi-MAC
> (0,360 m), qui n'est utilisée nulle part mais qu'on calcule spontanément en lisant « c/2 ».
> Prendre l'envergure pour la demi-corde fausse `μ` et `rα²` d'un facteur 52. Vient ensuite
> **`q`**, qui apparaît dans les deux sens à quelques lignes d'intervalle au §12.
