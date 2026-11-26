"""Bot Discord : suivi et pilotage du projet à distance, et questions en langage libre transmises à Claude Code.

    python bot_discord.py

Configuration dans discord_bot.json, à la racine du projet (à ne jamais partager) :
    {"token": "<jeton du bot>", "utilisateur": <ton identifiant Discord>, "salon": <identifiant du salon dédié>}
Le bot ne répond qu'à cet utilisateur : à tous ses messages dans le salon dédié et en message privé, et ailleurs
sur le serveur seulement quand il est mentionné (@bot).

Commandes :
    !aide                  rappel des commandes
    !etat                  campagne en cours, dernier contrôle de stabilisation, itération du solveur
    !resultats [campagne]  tableau des essais d'une campagne (la plus récente par défaut)
    !lancer <campagne>     lance python campagne.py <campagne> (ejecteur, ouies...), si aucun calcul ne tourne
    !lancer <script> [arguments]
                           lance un script Python du projet (racine ou outils/, sauf le bot), par exemple
                           !lancer main.py --pilote ; main.py et campagne.py seulement si aucun calcul ne tourne
    !arreter               arrête la campagne en cours et le solveur OpenFOAM
    !nouveau               oublie la conversation avec Claude et en commence une nouvelle
    !eteindre              éteint le PC (à confirmer par !eteindre confirmer dans la minute) ; un calcul en cours
                           est d'abord arrêté proprement, puis le PC s'éteint 60 s plus tard, applications fermées de force
    !annuler               annule une extinction programmée
    tout autre message     transmis à Claude Code, qui répond dans la même conversation

Droits de Claude (OUTILS_CLAUDE) : lecture du projet, modification de parametres.py et campagne.py, rien d'autre ;
il ne lance aucun calcul lui-même, il indique la commande !lancer à utiliser.
"""

import ast          # noms des campagnes, lus dans campagne.py sans l'exécuter
import asyncio      # appels longs sans bloquer le bot
import atexit       # notification d'arrêt
import ctypes       # fermeture de la fenêtre, extinction de Windows
import csv          # tableaux des campagnes
import datetime     # nom des journaux
import json         # configuration, réponses de Claude
import pathlib      # chemins des fichiers
import re           # noms des journaux
import shlex        # arguments des scripts lancés
import shutil       # recherche de claude.exe
import subprocess   # Claude Code, campagnes, arrêt des calculs
import os           # environnement des campagnes
import sys          # interpréteur Python courant
import urllib.request  # notification d'arrêt, sans passer par la connexion du bot

import discord  # client Discord

PROJET = pathlib.Path(__file__).resolve().parent
CONFIG = PROJET / "discord_bot.json"
SESSION = PROJET / "archives" / "journaux" / "bot_discord_session.txt"  # conversation Claude en cours
LIMITE = 1900  # caractères par message Discord (2000 au plus)
CALCULS = ("campagne.py", "main.py")  # scripts qui pilotent OpenFOAM : un seul à la fois
# Le bot tourne sans console (pythonw) : sans ce drapeau, chaque programme console lancé ouvrirait sa fenêtre.
# La console cachée est héritée par les descendants (main.py, wsl, OpenFOAM...).
SANS_FENETRE = subprocess.CREATE_NO_WINDOW

OUTILS_CLAUDE = ["Read", "Glob", "Grep", "Edit(./parametres.py)", "Edit(./campagne.py)"]
INTERDITS_CLAUDE = ["Read(./discord_bot.json)", "Read(./discord_webhook.txt)", "Bash", "PowerShell", "Write",
                    "WebFetch", "WebSearch", "Agent"]
CONSIGNE_CLAUDE = (
    "Tu es interrogé à distance, par Discord, par l'utilisateur du projet RC_CFD (CFD OpenFOAM d'un avion à réaction "
    "radiocommandé). Réponds en français, de façon concise : chaque message Discord est limité à 2000 caractères, "
    "évite les grands tableaux. Tu peux lire les fichiers du projet (résultats dans archives/, bilans, essais.csv, "
    "journaux) et modifier parametres.py et campagne.py. Tu ne peux exécuter aucune commande : pour lancer, suivre "
    "ou arrêter un calcul, indique à l'utilisateur la commande Discord à envoyer (!lancer <campagne>, !lancer <script> [arguments], "
    "!etat, !arreter). Ne lis jamais discord_bot.json ni discord_webhook.txt."
)


def ouvrir_vscode():
    """Ouvre VS Code sur le projet s'il n'est pas déjà lancé ; vrai s'il a fallu l'ouvrir."""
    lances = subprocess.run(["tasklist", "/FI", "IMAGENAME eq Code.exe", "/NH"], capture_output=True, text=True,
                            creationflags=SANS_FENETRE).stdout
    if "Code.exe" in lances:
        return False
    commande = shutil.which("code")  # ...\Microsoft VS Code\bin\code.cmd, à côté de Code.exe
    exe = pathlib.Path(commande).parent.parent / "Code.exe" if commande else \
        pathlib.Path.home() / "AppData" / "Local" / "Programs" / "Microsoft VS Code" / "Code.exe"
    # Réduit dans la barre des tâches, sans prendre le focus
    demarrage = subprocess.STARTUPINFO(dwFlags=subprocess.STARTF_USESHOWWINDOW, wShowWindow=7)  # SW_SHOWMINNOACTIVE
    subprocess.Popen([str(exe), str(PROJET)], startupinfo=demarrage, creationflags=subprocess.DETACHED_PROCESS)
    return True


def claude_exe():
    """claude dans le PATH, sinon l'exécutable de l'extension VS Code la plus récente."""
    if chemin := shutil.which("claude"):
        return chemin
    candidats = sorted((pathlib.Path.home() / ".vscode" / "extensions").glob(
        "anthropic.claude-code-*/resources/native-binary/claude.exe"), key=lambda p: p.stat().st_mtime)
    if not candidats:
        raise FileNotFoundError("Claude Code introuvable : ni dans le PATH, ni dans les extensions VS Code")
    return str(candidats[-1])


def demander_a_claude(message):
    """Transmet le message à Claude Code (mode non interactif), dans la conversation en cours ; renvoie sa réponse."""
    commande = [claude_exe(), "-p", message, "--output-format", "json", "--permission-mode", "dontAsk",
                "--allowedTools", *OUTILS_CLAUDE, "--disallowedTools", *INTERDITS_CLAUDE,
                "--append-system-prompt", CONSIGNE_CLAUDE]
    if SESSION.exists():
        commande += ["--resume", SESSION.read_text().strip()]
    try:
        execution = subprocess.run(commande, cwd=PROJET, capture_output=True, text=True, encoding="utf-8",
                                   timeout=900, creationflags=SANS_FENETRE)
    except subprocess.TimeoutExpired:
        return "Claude n'a pas répondu en 15 minutes : demande abandonnée."
    try:
        reponse = json.loads(execution.stdout)
    except json.JSONDecodeError:
        return f"Réponse illisible de Claude (code {execution.returncode}) :\n{(execution.stdout or execution.stderr)[-1500:]}"
    if reponse.get("session_id"):
        SESSION.parent.mkdir(parents=True, exist_ok=True)
        SESSION.write_text(reponse["session_id"])
    return reponse.get("result") or f"Claude n'a rien renvoyé ({reponse.get('subtype', 'erreur inconnue')})."


def processus(motif):
    """Identifiants des processus Python dont la ligne de commande contient `motif`, un par programme lancé.

    Le python.exe d'un environnement virtuel relance l'interpréteur principal en sous-processus, avec la même ligne
    de commande : seul le processus de tête est gardé (taskkill /T arrête aussi ses descendants).
    """
    script = (f"Get-CimInstance Win32_Process | Where-Object {{ $_.CommandLine -like '*{motif}*' -and "
              "$_.Name -like 'python*' } | ForEach-Object { [string]$_.ProcessId + ' ' + $_.ParentProcessId }")
    sortie = subprocess.run(["powershell", "-NoProfile", "-Command", script], capture_output=True, text=True,
                            creationflags=SANS_FENETRE)
    couples = [tuple(map(int, ligne.split())) for ligne in sortie.stdout.splitlines() if len(ligne.split()) == 2]
    trouves = {pid for pid, _ in couples}
    return [pid for pid, parent in couples if parent not in trouves]


def campagne_recente():
    """Dossier de la campagne dont le journal a bougé en dernier, ou None."""
    journaux = sorted((PROJET / "archives").glob("campagne_*/campagne.log"), key=lambda p: p.stat().st_mtime)
    return journaux[-1].parent if journaux else None


def etat():
    lignes = [f"Calcul en cours : {'oui' if any(processus(calcul) for calcul in CALCULS) else 'non'}"]
    if processus("main.py") and not processus("campagne.py"):  # balayage lancé seul : avancement des incidences
        avancement = json.loads((PROJET / "cas_openfoam" / "avancement.json").read_text())
        en_cours = avancement["en_cours"]["alpha"] if avancement["en_cours"] else "-"
        lignes.append(f"Balayage : incidences faites {avancement['faites']}, en cours {en_cours}°")
    elif dossier := campagne_recente():
        journal = dossier.joinpath("campagne.log").read_text(encoding="utf-8", errors="replace").splitlines()
        utiles = [l.strip() for l in journal if l.startswith(("=====", "  Dérives", "Incidence"))]
        lignes += [f"Campagne : {dossier.name.removeprefix('campagne_')}", *utiles[-4:]]
    solveurs = sorted((PROJET / "cas_openfoam").glob("log.rhoSimpleFoam_*"), key=lambda p: p.stat().st_mtime)
    if solveurs:
        iterations = [l for l in solveurs[-1].read_text(errors="replace").splitlines() if l.startswith("Time = ")]
        modifie = datetime.datetime.fromtimestamp(solveurs[-1].stat().st_mtime).strftime("%H:%M")
        if iterations:
            lignes.append(f"Solveur : itération {iterations[-1].split()[-1]} (journal écrit à {modifie})")
    return "\n".join(lignes)


def resultats(nom=None):
    dossier = PROJET / "archives" / f"campagne_{nom}" if nom else campagne_recente()
    tableau = dossier / "essais.csv" if dossier else None
    if not tableau or not tableau.exists():
        return f"Pas de tableau pour la campagne {nom or '(aucune)'}."
    with tableau.open(encoding="utf-8") as f:
        essais = list(csv.DictReader(f, delimiter=";"))
    lignes = [f"Campagne {dossier.name.removeprefix('campagne_')} : {len(essais)} essai(s)",
              "valeur | effort net (captation) | p fond tube | ouïes | mélange"]
    for e in essais:
        valeur = pathlib.Path(e["valeur"]).stem if "/" in e["valeur"] else e["valeur"]
        lignes.append(f"{valeur} | {float(e['effort_net_captation']):+.1f} N | "
                      f"{e.get('p_secondaire') or '-'} Pa | {e.get('debit_ouies') or '-'} kg/s | "
                      f"{float(e['T_tube_moyenne']):.0f} °C")
    return "\n".join(lignes)


def campagnes():
    """Noms des campagnes définies dans le dictionnaire CAMPAGNES de campagne.py."""
    module = ast.parse((PROJET / "campagne.py").read_text(encoding="utf-8"))
    for noeud in module.body:
        if isinstance(noeud, ast.Assign) and getattr(noeud.targets[0], "id", None) == "CAMPAGNES":
            return [cle.value for cle in noeud.value.keys]
    return []


def scripts():
    """Scripts que !lancer peut exécuter : les .py de la racine du projet et de outils/, sauf le bot lui-même."""
    trouves = [*PROJET.glob("*.py"), *(PROJET / "outils").glob("*.py")]
    return sorted(f.relative_to(PROJET).as_posix() for f in trouves if f.name != pathlib.Path(__file__).name)


def lancer(commande):
    """!lancer <campagne> : campagne.py <campagne> ; !lancer <script> [arguments] : un script du projet."""
    try:
        mots = shlex.split(commande, posix=True)
    except ValueError as erreur:
        return f"Commande illisible ({erreur})."
    autorises = scripts()
    if mots and mots[0] in campagnes():
        mots = ["campagne.py", *mots]
    if not mots or mots[0] not in autorises:
        return (f"Ni campagne ni script du projet : « {commande} ». " if mots else "") + \
               f"Campagnes : {', '.join(campagnes())}. Scripts : {', '.join(autorises)}. " \
               "Exemples : !lancer ouies, !lancer main.py --pilote"
    script, arguments = mots[0], mots[1:]
    if script in CALCULS and any(processus(calcul) for calcul in CALCULS):
        return "Un calcul tourne déjà : !etat pour le suivre, !arreter pour l'interrompre."
    nom = "_".join([pathlib.Path(script).stem, *arguments])
    nom = re.sub(r"[^\w.-]+", "_", nom).strip("_")[:80]
    journal = PROJET / "archives" / "journaux" / f"{nom}_{datetime.datetime.now():%Y-%m-%d_%Hh%M}.log"
    journal.parent.mkdir(parents=True, exist_ok=True)
    with journal.open("w", encoding="utf-8") as sortie:
        subprocess.Popen([sys.executable, "-u", script, *arguments], cwd=PROJET, stdout=sortie,
                         stderr=subprocess.STDOUT, creationflags=subprocess.CREATE_NEW_PROCESS_GROUP | SANS_FENETRE,
                         # pas de fenêtre PyVista en fin de calcul, matplotlib sans affichage
                         env={**os.environ, "PYTHONIOENCODING": "utf-8", "RC_CFD_ARRIERE_PLAN": "1", "MPLBACKEND": "Agg"})
    return f"Lancé : python {shlex.join(mots)}. Journal : {journal.relative_to(PROJET).as_posix()}." + \
        (" Suivi : !etat" if script in CALCULS else "")


def arreter():
    identifiants = processus("campagne.py") + processus("main.py")
    for pid in identifiants:
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(pid)], capture_output=True, creationflags=SANS_FENETRE)
    from parametres import WSL  # noqa: E402 (distribution WSL d'OpenFOAM)
    subprocess.run(["wsl", "-d", WSL, "pkill", "-f", "rhoSimpleFoam|snappyHexMesh|decomposePar|reconstructPar"],
                   capture_output=True, creationflags=SANS_FENETRE)
    return (f"Arrêté : {len(identifiants)} processus Python et le solveur OpenFOAM. "
            "La campagne reprendra à l'essai interrompu avec !lancer.") if identifiants else \
        "Aucun calcul en cours."


demande_extinction = None  # heure de la dernière demande !eteindre, en attente de confirmation


def eteindre(argument):
    """Extinction en deux temps : !eteindre demande, !eteindre confirmer (dans la minute) exécute."""
    global demande_extinction
    maintenant = datetime.datetime.now()
    if argument != "confirmer":
        demande_extinction = maintenant
        calcul = " Un calcul est en cours : il sera arrêté d'abord (!lancer le reprendra)." if any(processus(c) for c in CALCULS) else ""
        return f"Éteindre le PC ?{calcul} Envoie « !eteindre confirmer » dans la minute pour valider."
    if demande_extinction is None or (maintenant - demande_extinction).total_seconds() > 60:
        return "Pas de demande récente : envoie d'abord !eteindre, puis !eteindre confirmer dans la minute."
    demande_extinction = None
    arret = arreter() if any(processus(c) for c in CALCULS) else ""
    subprocess.run(["shutdown", "/s", "/f", "/t", "60", "/c", "Extinction demandée depuis Discord (bot RC_CFD)"],
                   creationflags=SANS_FENETRE)
    return (f"{arret}\n" if arret else "") + ("Le PC s'éteint dans 60 s, applications fermées de force, et le bot avec "
                                              "lui. !annuler pour l'empêcher.")


def annuler_extinction():
    execution = subprocess.run(["shutdown", "/a"], capture_output=True, text=True, creationflags=SANS_FENETRE)
    return "Extinction annulée." if execution.returncode == 0 else "Aucune extinction programmée."


async def repondre(canal, texte):
    """Envoie un texte long en plusieurs messages."""
    texte = texte or "(réponse vide)"
    for debut in range(0, len(texte), LIMITE):
        await canal.send(texte[debut:debut + LIMITE])


# Lancé sans fenêtre (pythonw, tâche planifiée au démarrage de la session) : messages dans un journal
if sys.stdout is None:
    (PROJET / "archives" / "journaux").mkdir(parents=True, exist_ok=True)
    sys.stdout = sys.stderr = open(PROJET / "archives" / "journaux" / "bot_discord.log", "a", encoding="utf-8",
                                   buffering=1)
    print(f"\n===== {datetime.datetime.now():%Y-%m-%d %H:%M} démarrage")
# Un seul bot à la fois, sinon chaque message recevrait deux réponses
if len(processus("bot_discord.py")) > 1:
    sys.exit("Un bot RC_CFD tourne déjà : ce second lancement s'arrête.")

if not CONFIG.exists():
    sys.exit(f"Configuration absente : créer {CONFIG.name} avec {{\"token\": \"...\", \"utilisateur\": 123456789}}")
config = json.loads(CONFIG.read_text(encoding="utf-8"))
arret_signale = False


def signaler_arret(raison):
    """Message « bot hors ligne » dans le salon dédié (ou par le webhook des campagnes), une seule fois.

    Envoyé par une requête HTTP directe, synchrone : il part même quand la connexion du bot se ferme.
    """
    global arret_signale
    if arret_signale:
        return
    arret_signale = True
    texte = f"Bot RC_CFD hors ligne ({raison}, {datetime.datetime.now():%H:%M})."
    if config.get("salon"):
        adresse = f"https://discord.com/api/v10/channels/{int(config['salon'])}/messages"
        entetes = {"Authorization": f"Bot {config['token']}"}
    elif (PROJET / "discord_webhook.txt").exists():
        adresse, entetes = (PROJET / "discord_webhook.txt").read_text().strip(), {}
    else:
        return
    requete = urllib.request.Request(adresse, data=json.dumps({"content": texte}).encode(), headers={
        **entetes, "Content-Type": "application/json", "User-Agent": "DiscordBot (RC_CFD, 1.0)"})
    try:
        urllib.request.urlopen(requete, timeout=4)
    except OSError as erreur:
        print(f"Notification d'arrêt non envoyée : {erreur}")


atexit.register(signaler_arret, "arrêt du programme")


# Fermeture de la fenêtre PowerShell, fermeture de session ou extinction de Windows : quelques secondes pour prévenir
@ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_uint)
def evenement_console(evenement):
    raisons = {2: "fenêtre fermée", 5: "fermeture de session Windows", 6: "extinction de Windows"}
    if evenement in raisons:
        signaler_arret(raisons[evenement])
    return False  # laisse Windows terminer le programme normalement


ctypes.windll.kernel32.SetConsoleCtrlHandler(evenement_console, True)

intentions = discord.Intents.default()
intentions.message_content = True  # à activer aussi dans le portail développeur (Message Content Intent)
client = discord.Client(intents=intentions)


@client.event
async def on_ready():
    salon = client.get_channel(int(config.get("salon", 0)))
    print(f"Bot connecté : {client.user}, à l'écoute de l'utilisateur {config['utilisateur']}"
          + (f" dans #{salon.name} ({salon.guild.name})" if salon else " (pas de salon dédié : mentions et messages privés)"))
    if salon:
        await salon.send("Bot RC_CFD en ligne. !aide pour les commandes.")


@client.event
async def on_message(message):
    if message.author.id != int(config["utilisateur"]) or message.author == client.user:
        return
    texte = message.content.strip()
    if client.user in message.mentions:  # dans n'importe quel salon : « @bot question »
        texte = texte.replace(client.user.mention, "").strip()
    elif message.guild is not None and message.channel.id != int(config.get("salon", 0)):
        return  # hors du salon dédié, le bot ne répond que quand on le mentionne
    mot, _, reste = texte.partition(" ")
    commandes = {
        "!aide": lambda: __doc__.split("Commandes :")[1].split("Droits")[0].strip(),
        "!etat": etat,
        "!resultats": lambda: resultats(reste.strip() or None),
        "!lancer": lambda: lancer(reste.strip()),
        "!arreter": arreter,
        "!nouveau": lambda: (SESSION.unlink(missing_ok=True), "Nouvelle conversation avec Claude.")[1],
        "!eteindre": lambda: eteindre(reste.strip()),
        "!annuler": annuler_extinction,
    }
    if mot not in ("!eteindre", "!annuler") and await asyncio.to_thread(ouvrir_vscode):
        await message.channel.send("VS Code n'était pas ouvert : je l'ai lancé sur le projet RC_CFD.")
    async with message.channel.typing():
        if mot in commandes:
            reponse = await asyncio.to_thread(commandes[mot])
        else:
            reponse = await asyncio.to_thread(demander_a_claude, texte)
    await repondre(message.channel, reponse)


client.run(config["token"])
