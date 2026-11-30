# Calcul PhoenixE (Phoenix avec elevons braqués de −8°, bord de fuite relevé, à cabrer) à 9° d'incidence, 50 m/s,
# demi-avion, moteur K-142G4. À comparer au 9° de la polaire Phoenix propre : Cm_delta, Cz_delta et traînée de trim
# (voir geometrie/NOTE_PhoenixE.md). Réglages de la campagne Phoenix de campagne.py, maillage identique.
#
#   powershell -ExecutionPolicy Bypass -File serie_PhoenixE_a9.ps1

Set-Location $PSScriptRoot
$env:RC_CFD_ARRIERE_PLAN = "1"  # pas de fenêtre interactive à la fin du calcul
$env:PYTHONIOENCODING = "utf-8"
$python = ".\.venv\Scripts\python.exe"
$nom = "PhoenixE_elev-8_50ms_a9"

$essai = @{
    stl_cfd = "geometrie/jet_PhoenixE_CFD_elevons_8deg_releves/jet_PhoenixE_elevons8_regions_marque.stl"
    zone_fine = @(@(1300, -115, -125), @(1680, 115, 118))
    debit_secondaire = $null; maillage_fin = $false; demi_avion = $true; derapage = 0
    U = 50.0; incidences = @(9); nom_archive = $nom; portance_suivie = $true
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
