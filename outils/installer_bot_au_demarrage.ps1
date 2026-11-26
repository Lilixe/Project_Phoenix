# Démarrage automatique du bot Discord RC_CFD à l'ouverture de ta session Windows (tâche planifiée, sans fenêtre).
#
#   Installer   : powershell -ExecutionPolicy Bypass -File outils\installer_bot_au_demarrage.ps1
#   Désinstaller: powershell -ExecutionPolicy Bypass -File outils\installer_bot_au_demarrage.ps1 -Desinstaller
#
# Le bot tourne avec pythonw (pas de fenêtre) ; ses messages vont dans archives\journaux\bot_discord.log.
# En cas d'arrêt inattendu, Windows le relance jusqu'à 5 fois, à une minute d'intervalle.
# Un seul bot à la fois : si un bot tourne déjà (fenêtre PowerShell), le second s'arrête de lui-même.
param([switch]$Desinstaller)

$nom = "RC_CFD bot Discord"
$projet = Split-Path -Parent $PSScriptRoot

if ($Desinstaller) {
    Unregister-ScheduledTask -TaskName $nom -Confirm:$false
    Write-Output "Tâche « $nom » supprimée."
    return
}

$utilisateur = "$env:USERDOMAIN\$env:USERNAME"
$action = New-ScheduledTaskAction -Execute "$projet\.venv\Scripts\pythonw.exe" -Argument "bot_discord.py" -WorkingDirectory $projet
$declencheur = New-ScheduledTaskTrigger -AtLogOn -User $utilisateur
$reglages = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
    -ExecutionTimeLimit ([TimeSpan]::Zero) -RestartCount 5 -RestartInterval (New-TimeSpan -Minutes 1) -MultipleInstances IgnoreNew
$principal = New-ScheduledTaskPrincipal -UserId $utilisateur -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName $nom -Description "Bot Discord du projet RC_CFD (bot_discord.py), démarré à l'ouverture de session" `
    -Action $action -Trigger $declencheur -Settings $reglages -Principal $principal -Force | Out-Null

Write-Output "Tâche « $nom » installée : le bot démarrera à chaque ouverture de session."
Write-Output "Pour le démarrer tout de suite (après avoir fermé la fenêtre du bot en cours) : Start-ScheduledTask -TaskName '$nom'"
