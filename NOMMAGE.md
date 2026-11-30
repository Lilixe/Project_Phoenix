# Le Phoenix — nommage et correspondance avec l'ancienne notation

Le 30/11/2026, la révision J a cessé d'être une lettre d'itération pour devenir
l'avion : elle s'appelle désormais **Phoenix**. La notation `revJ` a été retirée
partout — dossiers, scripts, documents, archives.

## Correspondance

| avant | après |
|---|---|
| `revJ` | `Phoenix` |
| `revJE` *(mêmes formes, elevons braqués)* | `PhoenixE` |
| `geomJ.py` | `geomPhoenix.py` |
| `cfdJ.py`, `cfdJE.py` | `cfdPhoenix.py`, `cfdPhoenixE.py` |
| `ouverturesJ.py`, `cl_jsonJ.py`, `verifJ.py` | `ouverturesPhoenix.py`, `cl_jsonPhoenix.py`, `verifPhoenix.py` |
| `interneJ.py`, `conduitsJ.py`, `nomenclatureJ.py` | `internePhoenix.py`, `conduitsPhoenix.py`, `nomenclaturePhoenix.py` |
| « révision J », « rev J » dans la prose | « Phoenix » |

## Ce qui garde sa lettre, et pourquoi

**Les révisions antérieures — rev D, E, F, G, H, I — gardent la leur.** Ce sont des
états de la géométrie qui ont réellement existé et que les notes de campagne
comparent entre eux : renommer la rev H en « Phoenix-2 » rendrait ces notes
illisibles. Le Phoenix est l'aboutissement de cette série, pas son effacement.

**`geomE.py` garde son E.** C'est la forme externe de la révision E2, socle dont le
Phoenix hérite en lui appliquant ses écarts (aile à z −20, anhédral 6°). Le module
décrit la rev E, pas l'avion.

**Le contenu des journaux d'`archives/` n'a pas été réécrit.** Les dossiers de runs
ont été renommés, mais les fichiers `.log` qu'ils contiennent citent encore les
chemins et les noms de scripts tels qu'ils étaient au moment du calcul
(`serie_revJ_beta8.ps1`, par exemple). C'est volontaire : un journal est un compte
rendu daté, on ne le corrige pas après coup. La table ci-dessus suffit à le relire.

## Vérifications faites au moment du renommage

- 207 identifiants et 163 tournures de prose remplacés dans 57 fichiers texte ;
- 38 fichiers et 14 dossiers suivis renommés par `git mv`, qui préserve l'historique ;
- 48 éléments renommés hors suivi git (archives, journaux, maillages, PDF) ;
- les deux fichiers Git LFS gardent leur pointeur de 133 octets dans l'index, et
  `.gitattributes` a suivi leurs nouveaux noms ;
- les 54 scripts Python compilent, les 11 chemins construits à l'exécution pointent
  tous sur un dossier existant, et la chaîne CAO s'importe de bout en bout.

## Côté documents du projet Claude

Les documents **normatifs** — ceux qu'on ouvre pour construire ou pour voler — ont été
renommés et mis à jour :

| avant | après |
|---|---|
| `SYNTHESE-PROJET-revJ.md` | `SYNTHESE-PROJET-Phoenix.md` |
| `REFERENCE-revJ-synthese-definitive.md` | `REFERENCE-Phoenix-synthese-definitive.md` |
| `DOSSIER-CAO-revJ-modele-et-nomenclature.md` | `DOSSIER-CAO-Phoenix-modele-et-nomenclature.md` |
| `placard-de-limitations-...-revJ.md` | `placard-de-limitations-...-Phoenix.md` |
| `liaison-pied-de-derive-revJ.md` | `liaison-pied-de-derive-Phoenix.md` |
| `ANNEXE-lexique-formules-et-conventions.md` | *(nom inchangé, contenu aligné)* |

Les **onze notes d'analyse de la campagne** — thermique, modes dynamiques, flottement, entrée
d'air, résultats, implantation, charges, polaire équilibrée, elevons braqués, entrée plaquée —
gardent leur nom en `revJ`. Même raison que pour les journaux d'`archives/` : ce sont des
comptes rendus datés d'une campagne qui s'appelait alors ainsi. Les renommer sans réécrire
leur contenu créerait un document nommé « Phoenix » dont le texte parle de la révision J ;
les réécrire reviendrait à retoucher un relevé après coup. La synthèse et la référence,
elles, portent les chiffres définitifs.
