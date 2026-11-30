# Calcul Phoenix (tuyère directe) à 3° d'incidence (vol de croisière, α 2,5–3°) et 8° de dérapage, 50 m/s, avion complet, moteur K-142G4.
# Complète le cas 8° / 8° : Clβ et Cnβ près de l'incidence de croisière.
# Réglages de la campagne Phoenix de campagne.py, sauf avion complet et dérapage.
#
#   powershell -ExecutionPolicy Bypass -File serie_Phoenix_a3_beta8.ps1

Set-Location $PSScriptRoot
$env:RC_CFD_ARRIERE_PLAN = "1"  # pas de fenêtre interactive à la fin du calcul
$env:PYTHONIOENCODING = "utf-8"
$python = ".\.venv\Scripts\python.exe"
$nom = "Phoenix_50ms_a3_b8"

$essai = @{
    stl_cfd = "geometrie/jet_Phoenix_CFD/jet_Phoenix_CFD_regions_directe_marque.stl"
    zone_fine = @(@(1300, -115, -125), @(1680, 115, 118))
    debit_secondaire = $null; maillage_fin = $false; demi_avion = $false; derapage = 8
    U = 50.0; incidences = @(3); nom_archive = $nom; portance_suivie = $true
    debit_air = 0.322; debit_jet = 0.3293; vitesse_jet = 416.4; T_jet = 750
}

$env:RC_CFD_ESSAI = $essai | ConvertTo-Json -Compress -Depth 5
Write-Host "$(Get-Date -Format 'dd/MM HH:mm') $nom : $env:RC_CFD_ESSAI"
New-Item -ItemType Directory -Force archives\journaux | Out-Null
$journal = "archives\journaux\$nom.log"
& $python -u main.py *>&1 | Out-File -Encoding utf8 $journal
if ($LASTEXITCODE -ne 0) { Write-Host "$nom arrêté (code $LASTEXITCODE), voir $journal"; exit 1 }
$archive = (Get-ChildItem archives -Directory -Filter "*_$nom" | Sort-Object Name | Select-Object -Last 1).FullName
Write-Host "$(Get-Date -Format 'dd/MM HH:mm') calcul terminé : $archive"
