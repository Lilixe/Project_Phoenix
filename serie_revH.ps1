# Calcul rev H (entrée plaquée, fusion progressive à aire constante, écopes retirées), moteur K-142G4, à 0° et 50 m/s, demi-avion,
# mêmes post-traitements que serie_revG.ps1. Écopes retirées : zone fine de la rev E (z de -105 à +105 mm).
#
#   powershell -ExecutionPolicy Bypass -File serie_revH.ps1

Set-Location $PSScriptRoot
$env:RC_CFD_ARRIERE_PLAN = "1"  # pas de fenêtre interactive à la fin du calcul
$env:PYTHONIOENCODING = "utf-8"
$python = ".\.venv\Scripts\python.exe"
$nom = "revH_50ms_0deg"

$essai = @{
    stl_cfd = "geometrie/jet_revH_CFD/jet_revH_CFD_regions_ejecteur_marque.stl"
    zone_fine = @(@(1300, -115, -105), @(1680, 115, 105))
    debit_secondaire = $null; maillage_fin = $false; demi_avion = $true; derapage = 0
    U = 50.0; incidences = @(0); nom_archive = $nom
    debit_air = 0.322; debit_jet = 0.3293; vitesse_jet = 416.4; T_jet = 750
}
$decalage = "import runpy, sys, numpy as np, outils.zones as z; o = z.tableau_zones; " +
    "z.tableau_zones = lambda c, *a: o(c - np.array([0.05, 0, 0]), *a); " +
    "sys.argv = ['post_traitement.py', '--sans-fenetre']; runpy.run_path('post_traitement.py', run_name='__main__')"

$env:RC_CFD_ESSAI = $essai | ConvertTo-Json -Compress -Depth 5
Write-Host "$(Get-Date -Format 'dd/MM HH:mm') $nom : $env:RC_CFD_ESSAI"
$journal = "archives\journaux\$nom.log"
& $python -u main.py *>&1 | Out-File -Encoding utf8 $journal
if ($LASTEXITCODE -ne 0) { Write-Host "$nom arrêté (code $LASTEXITCODE), voir $journal"; exit 1 }

$archive = (Get-ChildItem archives -Directory -Filter "*_$nom" | Sort-Object Name | Select-Object -Last 1).FullName
& $python -u mesure_revE.py "$archive\mesures_revE.json" 0.3293 *>&1 | Out-File -Encoding utf8 -Append $journal
if ($LASTEXITCODE -ne 0) { Write-Host "$nom : mesures impossibles, voir $journal"; exit 1 }
& $python -u -c $decalage *>&1 | Out-File -Encoding utf8 -Append $journal
if ($LASTEXITCODE -ne 0) { Write-Host "$nom : zones décalées impossibles, voir $journal"; exit 1 }
Copy-Item resultats\incidence_00.0\trainee_interne_zones.txt "$archive\trainee_interne_zones_decalees_50mm.txt"
Write-Host "$(Get-Date -Format 'dd/MM HH:mm') calcul terminé : $archive"
