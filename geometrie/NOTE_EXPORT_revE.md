# Révision E / K-142G4 — export CFD corrigé (02/11/2026)

## Réponses aux trois questions

**1. Les bouches sont ouvertes.** Le défaut venait de la bosse de compression DSI :
unionnée au corps avant le perçage du conduit, puis protégée par le plan de lèvre, elle
laissait une face pleine en travers de la bouche à x 560. Le conduit était donc une cavité
borgne. La construction est reprise sur le principe de la révision D : **une joue
(carénage) autour du conduit, percée d'un alésage qui part en avant de la lèvre** — le
tunnel traverse forcément. Vérifié non par un contrôle de parité mais par un **remplissage
par diffusion** sur une grille de 6 mm : les 16 points de contrôle (bouches, conduit à
x 900 / 1100 / 1340, devant engine_face, devant jet_inlet, tube, sortie, baie en trois
points, annulaire de culot, les trois ouïes) sont tous reliés à l'infini amont, et il n'y
a **qu'une seule région de vide**, donc aucune poche fermée.

**2. La section de jet n'est pas Ø68 — c'était mon erreur.** Ø68 était le diamètre du
tube, pas celui du jet. Le disque `jet_inlet` est maintenant **Ø52 à x 1610**, et les
conditions sont résolues pour être cohérentes entre elles :

| | valeur |
|---|---|
| patch | `jet_inlet`, disque plan à x 1610 |
| aire | 2 122,4 mm² (Ø52,0) |
| débit de gaz | 0,3293 kg/s (air 0,322 + carburant 0,0073) |
| vitesse à imposer | **416,4 m/s** |
| température totale | 1 023,15 K (750 °C, EGT max K-142G4) |
| température statique | 947,7 K |
| masse volumique | 0,3725 kg/m³ |
| Mach | 0,69 |
| poussée brute de quantité de mouvement | 137,1 N |

Le triplet (V, T_statique, ρ) est la solution de ρ·A·V = ṁ avec ρ = p_amb/(R·T_stat) et
T_stat = T_tot − V²/2c_p. **Ne pas réutiliser les valeurs de la révision D**
(1 400,9 mm², 0,2352 kg/s, 434,7 m/s) : elles décrivent la P100-RX.

**3. Les ouïes avaient été oubliées à l'export.** Elles étaient dans le script, mais
l'union au solide de baie a échoué silencieusement (booléens enchaînés sans nettoyage) et
rien n'a percé la peau. Il y en a maintenant **trois**, au format de la révision D, avec la
méthode « largeur équivalente » (fente rétrécie au taux de passage libre de la grille, les
barreaux ne sont pas modélisés) :

| ouïe | face | x | y brut | aire brute | passage libre | aire efficace |
|---|---|---|---|---|---|---|
| dorsale_d1 | dessus | 1400-1530 | 28…78 | 6 500 mm² | 0,663 | 4 310 mm² |
| dorsale_g1 | dessus | 1400-1530 | −78…−28 | 6 500 mm² | 0,663 | 4 310 mm² |
| ventrale1 | dessous | 1420-1550 | ±35 | 9 100 mm² | 0,672 | 6 115 mm² |

La baie a **deux débouchés** : l'annulaire d'entrée d'échappement (ouvert en variante
éjecteur, fermé en variante scellée) et l'**annulaire de culot de 33 cm²**, ouvert dans les
deux cas. Sans ce second débouché la variante scellée serait un cul-de-sac et ne donnerait
aucun débit de refroidissement — les deux géométries ne diffèrent donc bien que par
l'anneau, mais l'annulaire de culot existe dans les deux.

## Deux conséquences de forme, qu'il faut accepter ou refuser

**La poupe grossit.** Le tube V2B (confinement Ø112 de V2A, sortie Ø88 de V1P) impose, par
la règle des sections à arête, une demi-largeur de 62 et une demi-hauteur de 60/62 à
x 2000, au lieu de 50/48/50. C'est ce qui dégage les 33 cm² d'annulaire de culot.

**L'entrée d'air redevient une joue.** La K-142G4 avale 0,322 kg/s au lieu de 0,230 : la
branche passe de Ø52 à Ø58 et la bouche de 23,8 à 31,3 cm². Une bouche de cette taille ne
tient plus affleurée au flanc — le carénage ressort d'environ 60 mm, comme en révision D
(51 mm). **La signature DSI du rendu E1 disparaît au profit d'une écope type Mirage, avec
une lèvre en flèche inverse de 28° conservée.** Si la silhouette compte plus que la
poussée, c'est un argument pour rester sur la P100-RX.

## Maillage

La zone fine de la révision D (x 1250-1600) est à recaler : avec la K-142G4 le moteur
occupe **x 1375-1610** et le tube démarre à 1635, donc viser **x 1300-1680**. La joue
d'entrée et la cloche de bouche sont neuves et méritent le même raffinement sur
**x 640-1210**.

## Contrôles passés sur les deux exports

| | éjecteur | scellé |
|---|---|---|
| triangles | 52 418 | 54 506 |
| étanche | oui | oui |
| composantes connexes | **1** | **1** |
| régions de vide | **1** (aucune poche fermée) | **1** |
| volume du corps | 63,502 L | 63,649 L |
| `engine_face` à x 1375 | 227 facettes planes, 5 280,4 mm², Ø82,0 | idem |
| `jet_inlet` à x 1610 | 227 facettes planes, 2 123,5 mm², Ø52,0 | idem |

Les 16 points de contrôle (bouches, conduit à x 900/1100/1340, devant `engine_face`,
devant `jet_inlet`, tube, sortie, baie en trois points, annulaire de culot, les trois
ouïes) sont tous reliés à l'infini amont, par remplissage par diffusion sur une grille de
6 mm — un test conservatif, puisque la voxelisation épaissit le solide et fermerait un
passage marginal.

Le tube est désormais tenu au corps par **trois pattes de suspension à 120°** (x 1650-1664,
12 mm d'épaisseur) : c'est ce qui ramène le modèle à une seule composante connexe, et c'est
par ailleurs la réalité du montage. Elles obstruent une petite part de la section de baie,
comptée dans les `gaine_x*`.

## Fichiers

```
jet_revE_CFD_ejecteur/
  jet_revE_CFD_regions_ejecteur.stl        ASCII, solide 'corps', 52 418 triangles
  jet_revE_CFD_ouvertures.stl              16 surfaces nommées
  CL_ecoulement_interne_revE.json
  jet_revE_CFD_regions_ejecteur_step.zip   STEP (66 Mo décompressé)
jet_revE_CFD_scelle/                        idem, variante scellée
_obsolete/                                  les deux exports précédents, à supprimer
```

Surfaces de mesure disponibles : `inlet_d`, `inlet_g`, `sortie_tuyau`, `sortie_baie`,
`annulaire_secondaire`, `veine_x1700`, `veine_x1900`, `vent_dorsale_d1`, `vent_dorsale_g1`,
`vent_ventrale1`, `gaine_x1420/1480/1540/1600/1700/1850`. Comme pour la révision D,
`debit_tube − jet` reste la mesure de référence du débit secondaire ; `annulaire_secondaire`
permet cette fois de le recouper directement (et vaut zéro en variante scellée).
