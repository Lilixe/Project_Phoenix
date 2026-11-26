# Révision D — écoulement interne : géométrie et conditions limites

Repère : x du nez vers la tuyère, y à droite, z vers le haut, **mm**, z = 0 sur l'axe de la turbine (passer en mètres avant OpenFOAM : facteur 0,001).
Régime : JetCat P100-RX à pleine puissance (154 000 tr/min), atmosphère standard au niveau de la mer, appareil à l'arrêt (p = 101 325 Pa, T = 288,15 K, ρ = 1,225 kg/m³).

## 1. Ce qu'il y a dans les fichiers

| Fichier | Contenu |
|---|---|
| `jet_revD_complet_interne.step` | Les 65 pièces de la rév. D + `fluide_admission` + `fluide_jet_echappement` + 5 surfaces `patch_*`. Cadres F790 et F1880 percés de l'écoulement, tuyère `tnozzle` percée de l'alésage du jet. |
| `jet_revD_CFD.step` | `corps_CFD` (enveloppe extérieure pleine, avec les canaux creusés et ouverts) + les 2 volumes de fluide + les 5 surfaces `patch_*`. Pour le maillage CFD. |
| `jet_revD_CFD_regions.stl` | Le même corps en STL ASCII multi-régions : `corps` (parois), `engine_face`, `jet_inlet`. Maillage étanche (chaque arête partagée par 2 triangles). |
| `jet_revD_CFD_ouvertures.stl` | Disques `inlet_d`, `inlet_g`, `sortie_tuyau`, seulement pour un domaine interne isolé. |
| `CL_ecoulement_interne_revD.json` | Les mêmes valeurs, lisibles par un script. |

## 2. Surfaces et conditions limites

| Surface | Plan | Aire | Condition proposée |
|---|---|---|---|
| `engine_face` (face moteur, entrée compresseur) | x = 1325 | 3739 mm² (Ø69) | **Sortie du domaine à débit massique imposé : 0,23 kg/s**. Vitesse moyenne 50,2 m/s à ρ = 1,225 (la note visait 50 m/s). |
| `jet_inlet` (entrée du jet) | x = 1570 | 1401 mm² (**Ø42,2**) | **Entrée à vitesse axiale uniforme 434,7 m/s, T totale 993 K (720 °C)**, débit 0,2352 kg/s. Pression statique de sortie supposée ambiante. |
| `inlet_d`, `inlet_g` (entrées d'air) | x = 700 | 1863 mm² chacune (Ø48,7) | Ouvertes sur l'extérieur : aucune condition propre en CFD externe. En domaine interne seul : pression totale ambiante. |
| `sortie_tuyau` | x = 1950 | 6082 mm² (Ø88) | Ouverte sur l'extérieur : aucune condition propre en CFD externe. |
| `corps` | — | — | Paroi. |

**Jet en sortie (pleine puissance)**

| Grandeur | Valeur | Origine |
|---|---|---|
| Débit massique des gaz | 0,2352 kg/s | 0,23 (note) + 0,0052 de carburant (390 ml/min × 0,80 kg/L) |
| Vitesse | 434,7 m/s (1565 km/h) | fiche JetCat |
| Température | 720 °C = 993 K (totale) ; 911 K (statique) | fiche JetCat (max) ; 650–700 °C en régime courant selon le glossaire du projet |
| Masse volumique | 0,386 kg/m³ | calcul, gaz parfait |
| Mach | 0,74 | calcul (sous-sonique, donc pression de sortie ≈ ambiante) |
| **Diamètre équivalent** | **42,2 mm** | **calcul par continuité (aire 1401 mm²). Il n'est pas dans la fiche.** |
| Poussée statique | 102 N | calcul ; cohérent avec les 100 N annoncés |

## 3. Sources et hypothèses

- **0,23 kg/s** : note du projet (cahier des charges §13, récapitulatif des équations), spec JetCat P100-RX.
- **Vitesse 1565 km/h, EGT 720 °C, 390 ml/min, rapport de pression 2,9** : [tableau de données JetCat (PDF)](https://chiefaircraft.com/pub/media/descriptions/pdf/jetcat-data.pdf) ; mêmes valeurs de vitesse et d'EGT (480–720 °C) chez [un revendeur](https://www.rccorner.ae/jetcat-p100-rx-jet-engine-set). La page constructeur n'a pas pu être consultée.
- **Écart à connaître** : ce même tableau JetCat donne **0,29 kg/s** pour le P100-RX. Je ne l'ai pas retenu : 0,29 × 435 m/s donnerait 126 N, alors que le moteur est donné pour 100 N, ce qui correspond à 0,23. Si 0,29 s'avérait juste, la vitesse dans les conduits passerait à ≈ 63 m/s.
- **Hypothèses** : gaz brûlés γ = 1,33, R = 288 J/kg/K, cp = 1150 J/kg/K ; kérosène 0,80 kg/L ; l'EGT lue dans le jet vaut la température totale ; profil de vitesse uniforme, sans rotation.
- **Le diamètre du jet est un diamètre équivalent calculé**, pas la vraie sortie de tuyère. Le tronc de cône `tnozzle` de la CAD (Ø80 → Ø72) est l'enveloppe extérieure de la tuyère, pas le passage des gaz : un jet uniforme sur Ø72 n'irait qu'à 150 m/s.

## 4. Points d'attention sur la géométrie

1. **Entrées d'air** : ce sont des trous Ø48,7 à arête vive dans la face plane avant des carénages. Une lèvre arrondie est disponible (`--lip 5` dans le script), mais elle fait apparaître des arêtes pincées dans le maillage ; elle est donc désactivée.
2. **Cône d'entrée (souris)** : il dépasse dans l'alésage de 3 à 10 mm côté fuselage. Il est laissé en matière, donc retiré du fluide.
3. **Fusion en Y** : la section passe de 3162 à 3739 mm² à x = 1150 (+18 %), à la limite des 15–20 % que le cahier des charges fixe. La vitesse passe de 59 à 50 m/s.
4. **Échappement** : le jet (Ø42) débouche dans un tube de poussée Ø108 → Ø88. L'espace annulaire autour de la tuyère est fermé à l'arrière du tube, donc sans air secondaire le calcul recirculera à l'intérieur du tube. Dans la réalité, l'air du compartiment moteur est entraîné. Ce passage n'existe pas dans la CAD et je ne l'ai pas inventé.
5. **Cadres F790 et F1880** : dans la rév. D, ils bouchaient partiellement le conduit d'admission (3077 mm³) et le tube de poussée (1033 mm³), car seule la paroi des tubes était découpée. Ils sont percés dans le STEP complet ; la modification est à reporter dans le modèle de la rév. D.
6. Le volume du maillage STL est inférieur d'environ 1 % à celui du solide à cause de la finesse du maillage (tolérance 0,05 mm). Le STEP est exact.

## 5. Utilisation

- Les trois régions du STL s'appellent `corps`, `engine_face`, `jet_inlet`. Le point intérieur de maillage doit être à l'extérieur de l'appareil (par exemple x = −500 mm).
- Pour régénérer : `python3 cfd_interne_revD.py <dossier> --parts <dossier jet_revD_parts>` (avec `jet_revD.py` et `enveloppe_revD.py` dans le même dossier). Le diamètre du jet se recalcule seul quand on change `ENG` en tête du script.
