# Campagne rev E, moteur K-142G4, à 0° et 50 m/s, demi-avion : éjecteur puis scellé, puis comparatif sur Discord.
# Chaque calcul passe ses réglages à main.py par RC_CFD_ESSAI (parametres.py n'est pas modifié), écrit son journal dans
# archives\journaux\<nom>.log et archive ses résultats dans archives\<date>_<nom>, avec :
#   mesures_revE.json                       sections du tube et de la baie, prises avant que le calcul suivant écrase les champs
#   trainee_interne_zones_decalees_50mm.txt zones de outils/zones.py décalées de 50 mm (ajouter 50 aux x des libellés)
# Après une interruption, relancer le script : les calculs déjà archivés sont sautés, celui en cours reprend.
#
#   powershell -ExecutionPolicy Bypass -File serie_revE.ps1

Set-Location $PSScriptRoot
$env:RC_CFD_ARRIERE_PLAN = "1"  # pas de fenêtre interactive à la fin de chaque calcul
$env:PYTHONIOENCODING = "utf-8"
$python = ".\.venv\Scripts\python.exe"

$communs = @{
    # Zone fine de V1P décalée avec le moteur (x 1375-1610, tube à partir de 1635)
    zone_fine = @(@(1300, -115, -105), @(1680, 115, 105))
    debit_secondaire = $null; maillage_fin = $false; demi_avion = $true; derapage = 0
    U = 50.0; incidences = @(0)
    # K-142G4 : voir geometrie\NOTE_EXPORT_revE.md
    debit_air = 0.322; debit_jet = 0.3293; vitesse_jet = 416.4; T_jet = 750
}
$decalage = "import runpy, sys, numpy as np, outils.zones as z; o = z.tableau_zones; " +
    "z.tableau_zones = lambda c, *a: o(c - np.array([0.05, 0, 0]), *a); " +
    "sys.argv = ['post_traitement.py', '--sans-fenetre']; runpy.run_path('post_traitement.py', run_name='__main__')"

function Echec($texte) {
    Write-Host $texte
    & $python recap_revE.py "[ECHEC] RC_CFD : campagne rev E, $texte"
    exit 1
}

New-Item -ItemType Directory -Force archives\journaux | Out-Null
foreach ($variante in "ejecteur", "scelle") {
    $nom = "revE_$($variante)_50ms_0deg"
    if (Get-ChildItem archives -Directory -Filter "*_$nom" -ErrorAction SilentlyContinue) {
        Write-Host "$nom : déjà archivé, sauté"
        continue
    }
    $essai = $communs.Clone()
    $essai.stl_cfd = "geometrie/jet_revE_CFD_$variante/jet_revE_CFD_regions_$($variante)_marque.stl"
    $essai.nom_archive = $nom
    $env:RC_CFD_ESSAI = $essai | ConvertTo-Json -Compress -Depth 5
    Write-Host "$(Get-Date -Format 'dd/MM HH:mm') $nom : $env:RC_CFD_ESSAI"
    $journal = "archives\journaux\$nom.log"
    & $python -u main.py *>&1 | Out-File -Encoding utf8 $journal
    if ($LASTEXITCODE -ne 0) { Echec "$nom arrêté (code $LASTEXITCODE), voir $journal" }

    $archive = (Get-ChildItem archives -Directory -Filter "*_$nom" | Sort-Object Name | Select-Object -Last 1).FullName
    & $python -u mesure_revE.py "$archive\mesures_revE.json" 0.3293 *>&1 | Out-File -Encoding utf8 -Append $journal
    if ($LASTEXITCODE -ne 0) { Echec "$nom : mesures impossibles, voir $journal" }
    & $python -u -c $decalage *>&1 | Out-File -Encoding utf8 -Append $journal
    if ($LASTEXITCODE -ne 0) { Echec "$nom : zones décalées impossibles, voir $journal" }
    Copy-Item resultats\incidence_00.0\trainee_interne_zones.txt "$archive\trainee_interne_zones_decalees_50mm.txt"
}
& $python recap_revE.py *>&1 | Out-File -Encoding utf8 archives\journaux\recap_revE.log
if ($LASTEXITCODE -ne 0) { Echec "comparatif impossible, voir archives\journaux\recap_revE.log" }
Write-Host "$(Get-Date -Format 'dd/MM HH:mm') campagne terminée"
