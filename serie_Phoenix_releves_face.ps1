# DC60 moyenné du Phoenix (tuyère directe) à α 0°, demi-avion, moteur K-142G4, jet « débit puis pression totale »,
# plafond 2000 itérations, avec les relevés de la face compresseur toutes les 10 itérations (outils/distorsion.py) :
#   1. 104 m/s : repart du champ convergé à α 2° (même maillage, même signature : on retire α 0° des incidences faites)
#   2. 50 m/s : calcul neuf, mêmes réglages que serie_Phoenix_0deg.ps1
# But : savoir si la bulle côté fuselage à la bouche (rapport de captation 0,40) existe déjà à 50 m/s (0,74), et la
# vraie valeur du DC60 à 104 m/s, où la pression de face oscille de ±200 Pa.
#
#   powershell -ExecutionPolicy Bypass -File serie_Phoenix_releves_face.ps1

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
    demi_avion = $true; derapage = 0; incidences = @(0); iterations_max = 2000
}

$cas = @(
    @{ nom = "Phoenix_104ms_0deg_releves"; U = 104.0 },
    @{ nom = "Phoenix_50ms_0deg_releves"; U = 50.0 }
)

foreach ($c in $cas) {
    $essai = $commun.Clone()
    $essai.U = $c.U
    $nom = $c.nom
    $essai.nom_archive = $nom
    # α 0° déjà calculé à cette vitesse sans relevés : on le retire des incidences faites
    & $python -c "import json,pathlib; f=pathlib.Path('cas_openfoam/avancement.json'); a=json.loads(f.read_text()); (a.get('calcul') or {}).get('U')==$($c.U) and a.update(faites=[x for x in a['faites'] if x!=0], en_cours=None); f.write_text(json.dumps(a))"
    $env:RC_CFD_ESSAI = $essai | ConvertTo-Json -Compress -Depth 5
    Write-Host "$(Get-Date -Format 'dd/MM HH:mm') $nom : $env:RC_CFD_ESSAI"
    $journal = "archives\journaux\$nom.log"
    & $python -u main.py *>&1 | Out-File -Encoding utf8 $journal
    if ($LASTEXITCODE -ne 0) { Write-Host "$nom arrete (code $LASTEXITCODE), voir $journal"; exit 1 }
    $archive = (Get-ChildItem archives -Directory -Filter "*_$nom" | Sort-Object Name | Select-Object -Last 1).FullName
    Write-Host "$(Get-Date -Format 'dd/MM HH:mm') calcul termine : $archive"
}
