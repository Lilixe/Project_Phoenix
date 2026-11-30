# Deux calculs Phoenix de base (tuyère directe), moteur K-142G4, jet « débit puis pression totale », enchaînés :
#   1. β 8° / α 14°, 50 m/s, avion complet (complète β8/α3 et β8/α8 : stabilité latérale à forte incidence).
#      Réglages de serie_Phoenix_a3_beta8.ps1 (plafond par défaut de parametres.py).
#   2. 104 m/s, α 0° et 2°, demi-avion, β 0 : ventilation (débits des ouïes, températures) à grande vitesse.
#      Réglages de serie_Phoenix_25ms_0deg.ps1, sauf U et incidences (plafond 2000 itérations).
#
#   powershell -ExecutionPolicy Bypass -File serie_Phoenix_b8a14_104ms.ps1

Set-Location $PSScriptRoot
$env:RC_CFD_ARRIERE_PLAN = "1"  # pas de fenêtre interactive à la fin du calcul
$env:PYTHONIOENCODING = "utf-8"
$python = ".\.venv\Scripts\python.exe"
New-Item -ItemType Directory -Force archives\journaux | Out-Null

$commun = @{
    stl_cfd = "geometrie/jet_Phoenix_CFD/jet_Phoenix_CFD_regions_directe_marque.stl"
    zone_fine = @(@(1300, -115, -125), @(1680, 115, 118))
    debit_secondaire = $null; maillage_fin = $false; portance_suivie = $true
    debit_air = 0.322; debit_jet = 0.3293; vitesse_jet = 416.4; T_jet = 750
}

$cas = @(
    @{ nom = "Phoenix_50ms_a14_b8"; demi_avion = $false; derapage = 8; U = 50.0; incidences = @(14) },
    @{ nom = "Phoenix_104ms_0-2deg_ptotale"; demi_avion = $true; derapage = 0; U = 104.0; incidences = @(0, 2); iterations_max = 2000 }
)

foreach ($c in $cas) {
    $essai = $commun.Clone()
    foreach ($k in $c.Keys) { if ($k -ne "nom") { $essai[$k] = $c[$k] } }
    $nom = $c.nom
    $essai.nom_archive = $nom
    $env:RC_CFD_ESSAI = $essai | ConvertTo-Json -Compress -Depth 5
    Write-Host "$(Get-Date -Format 'dd/MM HH:mm') $nom : $env:RC_CFD_ESSAI"
    $journal = "archives\journaux\$nom.log"
    & $python -u main.py *>&1 | Out-File -Encoding utf8 $journal
    if ($LASTEXITCODE -ne 0) { Write-Host "$nom arrete (code $LASTEXITCODE), voir $journal"; exit 1 }
    $archive = (Get-ChildItem archives -Directory -Filter "*_$nom" | Sort-Object Name | Select-Object -Last 1).FullName
    Write-Host "$(Get-Date -Format 'dd/MM HH:mm') calcul termine : $archive"
}
