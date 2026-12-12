# Arrera Neuron Network — Core (`ann-core`)

![Baniere Arrera Neuron Network](./baniere.png)

Moteur logique, neuronal et vocal **100 % Headless** pour développer des assistants personnels intelligents en **Python 3.14**.

[Readme in English](./readme_en.md) | [Frontend Tkinter (`ann-tkinter`)](https://github.com/ANN-Framework/Arrera-Neuron-Network-Tkinter)

---

## But du Projet

**Arrera Neuron Network (`ann-core`)** fournit le « cerveau » complet d'un assistant personnel : compréhension du langage naturel, routage hybride entre actions déterministes instantanées et modèle de langage local (LLM GGUF), synthèse/reconnaissance vocale hors-ligne, mémoire persistante et modules métier prêts à l'emploi.

En **Version 4.0**, le moteur adopte une **architecture 100 % Headless** :
- **Zéro dépendance graphique** : aucun import `tkinter`, `customtkinter`, `PIL` ou `arrera_tk` dans le dépôt, et aucun dossier `asset/` sur disque (les sons système sont synthétisés directement en mémoire).
- **Deux modes d'exécution** :
  1. **Mode Headless (Console / Serveur / Service)** : par défaut via `HeadlessGuiManager`, toutes les réponses (météo, actualités, tâches, agenda, etc.) sont restituées en texte ou en audio.
  2. **Mode Graphique (Frontend externe)** : n'importe quelle interface graphique peut se connecter au moteur en implémentant le contrat abstrait `IGestGui` et en l'injectant via `gest.set_gui_manager(...)`. Le prompt IA est alors rechargé automatiquement pour activer les outils visuels.

> Pour l'interface graphique officielle en Tkinter / CustomTkinter, consultez le dépôt dédié :
> 👉 **[`ann-tkinter` (Arrera-Neuron-Network-Tkinter)](https://github.com/ANN-Framework/Arrera-Neuron-Network-Tkinter)**

---

## Fonctionnalités

Le moteur repose sur une architecture hybride combinant des neurones déterministes rapides (`core_neuron`) et un routeur IA local (`IARouter`) :

### Cœur IA, Mémoire & Voix
* **IA Locale (GGUF via `llama_cpp_python`)** : classification d'intention, routage d'outils, chargement à la demande (*Lazy Loading*) et déchargement automatique de la RAM après inactivité.
* **Gestion des modèles IA** : catalogue de modèles locaux, recommandation selon le matériel (RAM, VRAM, CPU), téléchargement direct et support optionnel d'un dossier partagé sous Linux (`/arrera/ia_model`).
* **Mémoire & Session** : mémoire long-terme persistante (`gestMemoire`), suivi du contexte conversationnel court-terme (`gestSession`) et sauvegarde d'historique (`gestHistorique`).
* **Voix hors-ligne** : synthèse vocale (`piper-tts`) et reconnaissance vocale (`speechRecognition`), avec signaux sonores système générés en mémoire (`librairy/audio_data.py`).

### Modules Métier Activables (via `confNeuron`)
* **Temps & Organisation (`etatTime`)** :
  * **Horloge, Chronomètre & Minuteur** (`fncHorloge`) avec alertes sonores autonomes.
  * **Agenda** (`fncCalendar`) : ajout, suppression, consultation par date et répétitions.
  * **Tâches / To-Do** (`fncArreraTache`) : tâches du jour, en retard, terminées, globales ou par projet.
* **Services en ligne & API (`etatApi`)** :
  * **Météo & Alertes** (`fncMeteo` via `meteofrance_api`) : météo actuelle, demain, par créneau (matin, après-midi, soir, nuit) et alertes.
  * **GPS & Itinéraires** (`fncGPS`) : localisation, département, coordonnées et itinéraires.
  * **Actualités RSS** (`fncActualiter` via `feedparser`) : flux par thématique.
  * **Radio en streaming** (`fncRadio` via `pyradios` + `python-vlc`).
  * **Traduction** (`fncTraduction`) multi-langues.
  * **Briefings quotidiens** (`fncBrief` + `brief_enable`) : résumés matin, après-midi et soir (météo, tâches, actualités).
* **Services Locaux (`etatService`)** :
  * **Calculatrice** (`fncCalculatrice`) : opérations standard, nombres complexes et théorème de Pythagore.
  * **Lecture vocale** (`fncLecture`) : lecture à voix haute de textes longs.
  * **Correcteur orthographique** (`fncOrthographe`) : correction et copie dans le presse-papiers.
  * **Assistant Emails IA** (`fncMail`) : rédaction, correction stylistique et génération de réponses.
* **Bureautique & Projets (`etatWork`)** :
  * **Arrera Work** (`fncArreraWork`) : gestion de projets, manipulation de documents Word (`.docx`, `.odt`), tableurs Excel (`.xlsx`), fichiers Markdown (`.md` / `.amd`), tâches de projet et exécution de commandes.
* **Ouverture & Téléchargement (`etatOpen`)** :
  * **Lancement d'applications & sites** (`fonctionOpen`) : ouverture de logiciels configurés, sites favoris, URLs et documentation.
  * **Téléchargement multimédia** (`fncArreraVideoDownload` via `yt_dlp`) : téléchargement vidéo+audio ou audio seul.
* **Recherche Web (`etatSearch`)** :
  * **Recherche multi-moteurs** (`fncArreraSearch`) : Google, Brave, DuckDuckGo, Qwant, Ecosia, Bing, Perplexity, Amazon et recherche approfondie (*big search*).
* **Outils Développeur (`etatCodehelp`)** :
  * **CodeHelp** (`fncCodehelp`) : accès rapide aux documentations (Python, DevDocs, Microsoft, GitHub) et commandes Git natives (`init`, `status`, `add`, `commit`, `log`).
* **Conversation (`etatChatbot`)** :
  * Gestion des échanges conversationnels et réponses générales.
* **Réseau & Communication (`etatSocket`)** :
  * Serveur et client WebSocket (`gestSocket`) pour recevoir des commandes distantes ou dialoguer avec des applications tierces (ex. éditeur Markdown).

---

## Prérequis & Installation

### Prérequis Système
`ann-core` requiert **Python 3.14 exclusivement** (`==3.14.*`) ainsi que les bibliothèques système suivantes :

- **Linux (Debian / Ubuntu / Mint)** :
  ```bash
  sudo apt-get update
  sudo apt-get install python3.14 python3.14-dev xclip xsel vlc libportaudio2 portaudio19-dev libsndfile1 ffmpeg git
  ```
- **Linux (Fedora)** :
  ```bash
  sudo dnf install python3.14 python3.14-devel xclip xsel vlc portaudio portaudio-devel libsndfile ffmpeg git
  ```
- **Linux (Arch Linux)** :
  ```bash
  sudo pacman -S python xclip xsel vlc portaudio libsndfile ffmpeg git
  ```
- **macOS (Homebrew)** :
  ```bash
  brew install python@3.14 portaudio libsndfile ffmpeg
  brew install --cask vlc
  ```
- **Windows** : Python 3.14 (64-bit), VLC Media Player (64-bit), FFmpeg ajouté au `PATH`, et Visual Studio Build Tools (« Desktop development with C++ ») si aucune wheel précompilée n'est disponible pour `llama-cpp-python`.

### Installation du Package Python

```bash
# Installation directe depuis GitHub
pip install git+https://github.com/ANN-Framework/Arrera-Neuron-Network-Core.git@version4.0

# Ou installation locale en mode éditable
git clone -b version4.0 https://github.com/ANN-Framework/Arrera-Neuron-Network-Core.git
cd Arrera-Neuron-Network-Core
pip install -e .
```

---

## Comment Intégrer `ann-core`

### 1. Configurer l'assistant avec `confNeuron`

Toute initialisation passe par la dataclass [`confNeuron`](config/confNeuron.py) :

| Paramètre | Type | Défaut | Description |
| :--- | :--- | :--- | :--- |
| `name` | `str` | *(obligatoire)* | Nom de l'assistant (utilisé dans les prompts, réponses et sockets). |
| `lang` | `str` | *(obligatoire)* | Code langue (ex. `"fr"`). |
| `bute` | `str` | *(obligatoire)* | Description du rôle / but de l'assistant. |
| `createur` | `str` | *(obligatoire)* | Nom du créateur de l'assistant. |
| `listFonction` | `List[str]` | `[]` | Liste descriptive des fonctions présentées par l'assistant. |
| `moteurderecherche` | `str` | `""` | Moteur de recherche par défaut (`"google"`, `"duckduckgo"`, `"qwant"`, `"brave"`, etc.). |
| `etatService` | `int` (`0`/`1`) | `0` | Active Calculatrice, Lecture vocale, Orthographe et Emails IA. |
| `etatTime` | `int` (`0`/`1`) | `0` | Active Horloge, Chronomètre, Minuteur, Agenda et Tâches. |
| `etatOpen` | `int` (`0`/`1`) | `0` | Active l'ouverture d'applications/sites et le téléchargement `yt_dlp`. |
| `etatSearch` | `int` (`0`/`1`) | `0` | Active la recherche web multi-moteurs. |
| `etatChatbot` | `int` (`0`/`1`) | `0` | Active les réponses conversationnelles. |
| `etatApi` | `int` (`0`/`1`) | `0` | Active Météo, GPS, Actualités, Radio, Traduction et Briefs. |
| `etatCodehelp` | `int` (`0`/`1`) | `0` | Active les outils développeur et Git (`CodeHelp`). |
| `etatWork` | `int` (`0`/`1`) | `0` | Active Arrera Work (projets, Word, Excel, Markdown). |
| `etatSocket` | `int` (`0`/`1`) | `0` | Active le serveur/client WebSocket. |
| `brief_enable` | `int` (`0`/`1`) | `1` | Active les briefings automatiques (matin, après-midi, soir). |
| `lienDoc` | `str` | `""` | URL de la documentation de votre assistant. |
| `fichierLangue` | `str` | `""` | Dossier des phrases de langue (`"language/vouvoiment/"` ou `"language/tutoiment/"`). |
| `fichierKeyword` | `str` | `""` | Dossier des mots-clés (`"keyword/"`). |
| `voiceAssistant` | `bool` | `False` | Active le mode vocal (TTS / STT). |
| `ia_os_directory` | `bool` | `False` | Active la recherche des modèles GGUF dans le dossier partagé OS (`/arrera/ia_model` sous Linux). |

> **Note sur les ressources internes** : `language/vouvoiment/`, `language/tutoiment/` et `keyword/` sont embarqués dans le package et résolus automatiquement via `librairy/resource_lib.py`, même lorsque `ann-core` est importé depuis un projet externe.

---

### 2. Exemple Complet d'Intégration (Mode Headless)

Voici le cycle de vie complet de [`ABrain`](brain/brain.py) :

```python
from config.confNeuron import confNeuron
from brain.brain import ABrain

# 1. Créer la configuration
config = confNeuron(
    name="MonAssistant",
    lang="fr",
    bute="Assister l'utilisateur au quotidien",
    createur="Votre Nom",
    listFonction=[
        "donner la météo",
        "gérer les tâches et l'agenda",
        "résumer les actualités",
    ],
    moteurderecherche="google",
    etatService=1,
    etatTime=1,
    etatOpen=1,
    etatSearch=1,
    etatChatbot=1,
    etatApi=1,
    etatCodehelp=1,
    etatWork=1,
    etatSocket=0,
    brief_enable=1,
    lienDoc="https://exemple.com/doc",
    fichierLangue="language/vouvoiment/",  # ou "language/tutoiment/"
    fichierKeyword="keyword/",
    voiceAssistant=False,
    ia_os_directory=False,
)

# 2. Instancier le cerveau et démarrer
brain = ABrain(config=config)
message_accueil = brain.boot()
print(f"[{config.name}] : {message_accueil}")

# 3. Boucle d'interaction
try:
    while True:
        requete = input("Vous > ").strip()
        if not requete:
            continue

        # Traiter la requête
        brain.neuron(requete)

        # Récupérer le code de sortie et la réponse
        code_sortie = brain.getValeurSortie()
        sortie = brain.getListSortie()  # Liste [texte_principal, complement]
        reponse = sortie[0] if sortie else ""

        print(f"[{config.name}] ({code_sortie}) : {reponse}")

        # Code 15 = demande d'arrêt de l'assistant (shutdown déjà exécuté)
        if code_sortie == 15:
            break
finally:
    # Toujours fermer proprement si l'arrêt n'a pas déjà été déclenché par le code 15
    if brain.getValeurSortie() != 15:
        print(brain.shutdown())
```

#### Mise à jour périodique (`updateAssistant()`)
Si vous activez les **sockets** (`etatSocket=1`) ou les **briefings automatiques** (`brief_enable=1` avec GUI), appelez périodiquement `brain.updateAssistant()` (dans un thread dédié ou un timer UI) :

```python
if brain.updateAssistant():
    code = brain.getValeurSortie()
    sortie = brain.getListSortie()
    # Traiter l'événement (brief prêt, message socket reçu, etc.)
```

#### Codes de sortie (`brain.getValeurSortie()`)

| Code | Signification | Code | Signification |
| :--- | :--- | :--- | :--- |
| `0` | Aucune sortie | `13` | Lecture de tableur |
| `1` | Sortie textuelle normale | `14` | Ouverture d'un projet |
| `3` | Sortie actualités | `15` | Arrêt de l'assistant (`shutdown`) |
| `4` | Météo / Température / GPS | `16` | Création d'un fichier dans un projet |
| `5` | Sortie accompagnée d'une fenêtre GUI | `17` | Affichage de l'aide |
| `6` | Erreur actualités | `18` | Résumé tâches / agenda |
| `7` | Ouverture de fichier | `19` | Résumé complet réussi |
| `8` | Fermeture de fichier | `20` | Échec du résumé complet |
| `9` | Lecture de fichier | `21` | Fermeture de projet |
| `10` | Création d'un projet | `22` | Lancement de la radio |
| `11` | Erreur du résumé d'actualités | `23` | Ouverture GUI CodeHelp |
| `12` | Réussite du résumé d'actualités | | |

---

### 3. Connecter une Interface Graphique Personnalisée (`IGestGui`)

Par défaut, `ann-core` utilise [`HeadlessGuiManager`](gestionnaire/HeadlessGuiManager.py) (`is_gui_available() -> False`).
Pour connecter votre propre frontend (Tkinter, Qt, Web, etc.) :

1. Créez une classe héritant de [`IGestGui`](gestionnaire/IGestGui.py) et implémentez ses méthodes :
   - `is_gui_available() -> bool` (doit retourner `True`)
   - `get_prompt() -> str` (outils GUI exposés au LLM)
   - `setGUIActive(gui: str, parms=None)` / `launch_gui()` / `textOut()`
   - `activeAgenda()`, `activeTache()`, `activeHelp(texte)`, `activeMail()`
   - `active_morning_brief()`, `active_afternoon_brief()`, `active_evening_brief()`
   - `active_actu_all()`, `active_actu_main()`, `active_actu_tech()`, `active_actu_culture()`, `active_actu_sport()`, `active_actu_science()`
2. Injectez votre gestionnaire juste après l'instanciation de `ABrain` :

```python
gest = brain.getGestionnaire()
gest.set_gui_manager(MonGuiManager(gest))
```

`set_gui_manager(...)` met automatiquement à jour le gestionnaire GUI et recharge le prompt système du LLM (`reload_main_prompt()`).

---

### 4. Accès Direct au `gestionnaire` et aux Fonctions Métier (`gestFNC`)

Vous pouvez accéder directement aux composants internes sans passer par `brain.neuron(...)` :

```python
gest = brain.getGestionnaire()
fnc = gest.getGestFNC()

# Modules métier (disponibles si le flag etat* correspondant vaut 1)
meteo = fnc.getFNCMeteo()
taches = fnc.getFNCTask()
agenda = fnc.getFNCCalendar()
horloge = fnc.getFNCHorloge()
actu = fnc.getFNCActu()
traduction = fnc.getFNCTraduction()
work = fnc.getFNCWork()
calculatrice = fnc.getFNCCalculatrice()
mail = fnc.getFNCMail()

# Paramètres utilisateur (user.json), IA et voix
user_conf = gest.getUserConf()
gest_ia = gest.getGestIA()
voice = gest.getArrVoice()

# Utilitaires d'état IA sur ABrain
brain.is_ia_busy()
brain.get_ia_queue_size()
brain.reload_ia()
```

### 5. Bonnes Pratiques & Cycle de Vie

* **Une seule instance `ABrain` par processus** : évitez d'instancier plusieurs cerveaux simultanément (conflits audio/micro et surcharge RAM pour le modèle GGUF).
* **Gestion automatique de la RAM** : le LLM local est chargé à la demande (*Lazy Loading*) et déchargé automatiquement après inactivité avec libération mémoire native multi-OS.
* **Applications asynchrones (FastAPI, bots, etc.)** : `brain.neuron(...)` étant bloquant, exécutez-le dans un thread dédié (ex. `loop.run_in_executor(...)` ou `threading.Thread`) et protégez les appels concurrents avec un verrou (`threading.Lock`).
* **Fermeture propre** : appelez toujours `brain.shutdown()` dans un bloc `try...finally` ou lors de l'arrêt du processus afin de décharger le LLM, fermer les sockets et sauvegarder l'historique.

---

## Architecture du Projet

```text
ArreraNeuronNetwork/
├── brain/               # Contrôleur central (ABrain) : boot, routage, updateAssistant, shutdown
├── config/              # Dataclass confNeuron, base de fêtes (listFete.json) et vérificateur de mises à jour
├── fnc/                 # Modules métier 100 % Headless (météo, agenda, tâches, work, mail, radio, etc.)
├── gestionnaire/        # Conteneur central (gestionnaire), contrat IGestGui, HeadlessGuiManager,
│                        # gestIA, gestFNC, gestNeuron, gestMemoire, gestSession, gestHistorique,
│                        # gestUserSetting, gestLangue, gestKeyword, gestSocket, gestSTR
├── instruction_ia/      # Prompts système spécialisés (dédoublonnage mémoire, mails, orthographe)
├── keyword/             # Mots-clés de déclenchement pour les commandes socket/interface
├── language/            # Fichiers de langue et personnalité (vouvoiment/ et tutoiment/)
├── librairy/            # Bas niveau : chargement GGUF (ArreraIALoad), téléchargement & recommandation
│                        # de modèles (model_downloader), voix hors-ligne (arrera_voice), sons en mémoire
│                        # (audio_data), WebSocket, détection OS, résolution de ressources (resource_lib)
├── neuron/              # Couche de routage : core_neuron (déterministe), IARouter (tool-calling LLM),
│                        # interface et markdown (gestion des messages sockets)
├── objet/               # Objets métier manipulés par fnc/ (Word/ODT, Excel, yt-dlp, Git, docs)
├── src/                 # Point d'entrée console de démonstration (lancé via main.py)
├── test_file/           # Scripts de tests fonctionnels manuels
└── tests/               # Tests unitaires automatisés (unittest)
```

---

## Lancement Console & Tests

Le dépôt inclut un lanceur console prêt à l'emploi ainsi que des tests sans interface graphique. Lancez ces commandes depuis la racine du dépôt, après `pip install -e .` :

```bash
# Lancer l'assistant de démonstration en mode console (Headless)
python main.py

# Tests unitaires automatisés
python -m unittest discover tests

# Tests fonctionnels manuels (sans GUI)
python test_file/test-fnc.py            # Teste les fonctions métier (fnc/)
python test_file/test-user-setting.py   # Teste la lecture/écriture des paramètres utilisateur
python test_file/test-voice.py          # Teste la synthèse et la reconnaissance vocale
```

---

## Licence

Copyright (C) 2023-2026 Baptiste Pauchet

Ce projet est distribué sous licence **GNU AGPL v3 ou ultérieure** (`AGPL-3.0-or-later`). Le texte complet, qui seul fait foi, est dans le fichier [LICENSE](./LICENSE). En résumé :

- Vous pouvez utiliser, modifier et redistribuer ce projet, y compris commercialement.
- Si vous distribuez une version modifiée ou une application basée sur ce projet, vous devez fournir son code source sous la même licence.
- Si des utilisateurs interagissent avec votre version modifiée à travers un réseau, vous devez aussi leur proposer son code source.

**Licence commerciale** : pour un usage incompatible avec l'AGPL, une licence séparée peut être demandée à l'auteur.

Les dépendances, les modèles IA et les voix téléchargés depuis leurs dépôts officiels restent soumis à leurs propres licences.

---

## Liens Utiles

- **Frontend Tkinter officiel** : [Arrera-Neuron-Network-Tkinter (`ann-tkinter`)](https://github.com/ANN-Framework/Arrera-Neuron-Network-Tkinter)
- **Version anglaise** : [readme_en.md](./readme_en.md)
