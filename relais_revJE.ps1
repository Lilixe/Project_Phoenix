# Relais : attend la fin du calcul β 8° / α 3° (serie_revJ_a3_beta8.ps1), puis lance serie_revJE_a9.ps1.
# Ne lance rien si le calcul β s'est arrêté sur une erreur (cas_openfoam serait à examiner d'abord).
Set-Location $PSScriptRoot
$console = "archives\journaux\serie_revJ_a3_beta8_console.log"
while ($true) {
    $texte = Get-Content $console -Raw -Encoding utf8 -ErrorAction SilentlyContinue
    if ($texte -match "calcul termin") { break }
    if ($texte -match "arr.*(code") { Write-Host "$(Get-Date -Format 'dd/MM HH:mm') calcul β arrêté : revJE non lancé"; exit 1 }
    Start-Sleep 60
}
Write-Host "$(Get-Date -Format 'dd/MM HH:mm') calcul β terminé, lancement de revJE"
powershell -ExecutionPolicy Bypass -File serie_revJE_a9.ps1 *>&1 | Out-File -Encoding utf8 archives\journaux\serie_revJE_a9_console.log
