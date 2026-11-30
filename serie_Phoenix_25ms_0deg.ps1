# Calcul Phoenix (tuyère directe) à 0° d'incidence, 25 m/s, demi-avion, moteur K-142G4 plein gaz, jet « débit puis
# pression totale », plafond 2000 itérations. But : températures de l'appareil à basse vitesse (peu de refroidissement
# par le vent extérieur) pour estimer le refroidissement nécessaire. Parois adiabatiques : températures maximales.
# Réglages identiques à serie_Phoenix_0deg.ps1, sauf U.
#
#   powershell -ExecutionPolicy Bypass -File serie_Phoenix_25ms_0deg.ps1

Set-Location $PSScriptRoot
$env:RC_CFD_ARRIERE_PLAN = "1"  # pas de fenêtre interactive à la fin du calcul
$env:PYTHONIOENCODING = "utf-8"
$python = ".\.venv\Scripts\python.exe"
$nom = "Phoenix_25ms_0deg_ptotale"

$essai = @{
    stl_cfd = "geometrie/jet_Phoenix_CFD/jet_Phoenix_CFD_regions_directe_marque.stl"
    zone_fine = @(@(1300, -115, -125), @(1680, 115, 118))
    debit_secondaire = $null; maillage_fin = $false; demi_avion = $true; derapage = 0
    U = 25.0; incidences = @(0); iterations_max = 2000; nom_archive = $nom; portance_suivie = $true
    debit_air = 0.322; debit_jet = 0.3293; vitesse_jet = 416.4; T_jet = 750
}

$env:RC_CFD_ESSAI = $essai | ConvertTo-Json -Compress -Depth 5
Write-Host "$(Get-Date -Format 'dd/MM HH:mm') $nom : $env:RC_CFD_ESSAI"
New-Item -ItemType Directory -Force archives\journaux | Out-Null
$journal = "archives\journaux\$nom.log"
& $python -u main.py *>&1 | Out-File -Encoding utf8 $journal
if ($LASTEXITCODE -ne 0) { Write-Host "$nom arrete (code $LASTEXITCODE), voir $journal"; exit 1 }
$archive = (Get-ChildItem archives -Directory -Filter "*_$nom" | Sort-Object Name | Select-Object -Last 1).FullName
Write-Host "$(Get-Date -Format 'dd/MM HH:mm') calcul termine : $archive"
