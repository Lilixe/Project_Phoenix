# Calculs complémentaires de la géométrie V1P, enchaînés (environ 17 h en tout) :
#   1. dérapage de 5° à 4° d'incidence, avion complet
#   2. V1P_E6 (elevons modifiés) à 0°, 50 m/s, demi-avion : à comparer au 0° de la polaire V1P du 2026-10-17
#   3. grandes incidences à 50 m/s, demi-avion : 12° (recoupe la polaire du 2026-10-17) et 14°
#   4. basse vitesse, moteur plein gaz, 25 et 30 m/s, 8° et 10°
# Chaque calcul passe ses réglages à main.py par RC_CFD_ESSAI (parametres.py n'est pas modifié), écrit son journal
# dans archives\journaux\<nom>.log et archive ses résultats dans archives\<date>_<nom>.
# Après une interruption, relancer le script : les calculs déjà archivés sont sautés, celui en cours reprend.
#
#   powershell -ExecutionPolicy Bypass -File serie_V1P_complements.ps1

Set-Location $PSScriptRoot
$env:RC_CFD_ARRIERE_PLAN = "1"  # pas de fenêtre interactive à la fin de chaque calcul
$env:PYTHONIOENCODING = "utf-8"

# Réglages de maillage de la polaire V1P du 2026-10-17 (zone fine sur le compartiment moteur), pour comparer
$communs = @{
    stl_cfd = "geometrie/jet_revD_CFD_ouies_V1P/jet_revD_CFD_regions_ouies_V1P.stl"
    zone_fine = @(@(1250, -115, -105), @(1600, 115, 105))
    debit_secondaire = $null
    maillage_fin = $false
}
$calculs = @(
    # En premier : il reprend le maillage et les champs du pilote du 2026-10-19 s'ils sont encore dans cas_openfoam
    @{ nom = "V1P_50ms_beta5";    U = 50.0; incidences = @(4); derapage = 5; demi_avion = $false }
    @{ nom = "V1P_E6_50ms_0deg";  U = 50.0; incidences = @(0)
       stl_cfd = "geometrie/jet_revD_CFD_ouies_V1P_E6/jet_revD_CFD_regions_ouies_V1P_E6.stl" }
    @{ nom = "V1P_50ms_12-14deg"; U = 50.0; incidences = @(12, 14) }
    @{ nom = "V1P_25ms_pleingaz";  U = 25.0; incidences = @(8, 10) }
    @{ nom = "V1P_30ms_pleingaz";  U = 30.0; incidences = @(8, 10) }
)

New-Item -ItemType Directory -Force archives\journaux | Out-Null
foreach ($calcul in $calculs) {
    $nom = $calcul.nom
    if (Get-ChildItem archives -Directory -Filter "*_$nom" -ErrorAction SilentlyContinue) {
        Write-Host "$nom : déjà archivé, sauté"
        continue
    }
    $essai = $communs.Clone()
    foreach ($cle in $calcul.Keys) { if ($cle -ne "nom") { $essai[$cle] = $calcul[$cle] } }
    $essai.nom_archive = $nom
    $env:RC_CFD_ESSAI = $essai | ConvertTo-Json -Compress -Depth 5
    Write-Host "$(Get-Date -Format 'dd/MM HH:mm') $nom : $env:RC_CFD_ESSAI"
    & .\.venv\Scripts\python.exe -u main.py *>&1 | Out-File -Encoding utf8 "archives\journaux\$nom.log"
    if ($LASTEXITCODE -ne 0) {
        Write-Host "$nom : échec (code $LASTEXITCODE), voir archives\journaux\$nom.log"
        exit 1
    }
}
Write-Host "$(Get-Date -Format 'dd/MM HH:mm') série terminée"
