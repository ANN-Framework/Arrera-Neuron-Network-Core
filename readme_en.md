# Arrera Neuron Network — Core (`ann-core`)

![Arrera Neuron Network banner](./baniere.png)

A **100% headless** logic, neural and voice engine for building intelligent personal assistants in **Python 3.14**.

[Version française](./readme.md) | [Tkinter frontend (`ann-tkinter`)](https://github.com/ANN-Framework/Arrera-Neuron-Network-Tkinter)

---

## Project Goal

**Arrera Neuron Network (`ann-core`)** provides the complete "brain" of a personal assistant: natural language understanding, hybrid routing between instant deterministic actions and a local language model (GGUF LLM), offline speech synthesis and recognition, persistent memory, and ready-to-use feature modules.

**Version 4.0** uses a **100% headless architecture**:
- **No GUI dependency**: the repository never imports `tkinter`, `customtkinter`, `PIL` or `arrera_tk`, and has no `asset/` folder (system sounds are generated in memory).
- **Two execution modes**:
  1. **Headless mode (console / server / service)**: the default, through `HeadlessGuiManager`. Every response (weather, news, tasks, calendar, etc.) is returned as text or audio.
  2. **Graphical mode (external frontend)**: any GUI can connect to the engine by implementing the abstract `IGestGui` contract and injecting it with `gest.set_gui_manager(...)`. The AI prompt is then reloaded automatically to enable the visual tools.

> **Language note**: the assistant itself currently speaks **French**. The bundled language files are two French registers, formal (`vouvoiment`) and informal (`tutoiment`), and the internal prompts are written in French. Many class, method and parameter names are French too; they are kept as is in this document.

> For the official Tkinter / CustomTkinter interface, see **[`ann-tkinter`](https://github.com/ANN-Framework/Arrera-Neuron-Network-Tkinter)**.

---

## Features

The engine combines fast deterministic neurons (`core_neuron`) with a local AI router (`IARouter`).

### AI, Memory & Voice
* **Local AI (GGUF via `llama_cpp_python`)**: intent classification, tool routing, lazy loading, and automatic unloading from RAM after a period of inactivity.
* **AI model management**: catalog of local models, recommendation based on your hardware (RAM, VRAM, CPU), direct download, and optional shared folder on Linux (`/arrera/ia_model`).
* **Memory & session**: persistent long-term memory (`gestMemoire`), short-term conversation context (`gestSession`) and saved history (`gestHistorique`).
* **Voice**: speech synthesis (`piper-tts`) and speech recognition (`speechRecognition`), with system sounds generated in memory (`librairy/audio_data.py`).

### Optional Feature Modules (enabled through `confNeuron`)
* **Time & organization (`etatTime`)**:
  * **Clock, stopwatch & timer** (`fncHorloge`) with autonomous sound alerts.
  * **Calendar** (`fncCalendar`): add, delete, look up by date, and recurring events.
  * **Tasks / to-do** (`fncArreraTache`): today's, overdue, completed, global or per-project tasks.
* **Online services & APIs (`etatApi`)**:
  * **Weather & alerts** (`fncMeteo` via `meteofrance_api`): current weather, tomorrow, by time of day (morning, afternoon, evening, night) and alerts.
  * **GPS & routes** (`fncGPS`): location, French department, coordinates and routes.
  * **RSS news** (`fncActualiter` via `feedparser`): feeds by topic.
  * **Streaming radio** (`fncRadio` via `pyradios` + `python-vlc`).
  * **Translation** (`fncTraduction`) between multiple languages.
  * **Daily briefs** (`fncBrief` + `brief_enable`): morning, afternoon and evening summaries (weather, tasks, news).
* **Local services (`etatService`)**:
  * **Calculator** (`fncCalculatrice`): standard operations, complex numbers and the Pythagorean theorem.
  * **Read aloud** (`fncLecture`): reads long texts aloud.
  * **Spell checker** (`fncOrthographe`): correction and copy to clipboard.
  * **AI email assistant** (`fncMail`): drafting, style correction and reply generation.
* **Office & projects (`etatWork`)**:
  * **Arrera Work** (`fncArreraWork`): project management, Word documents (`.docx`, `.odt`), Excel spreadsheets (`.xlsx`), Markdown files (`.md` / `.amd`), project tasks and command execution.
* **Launching & downloading (`etatOpen`)**:
  * **Applications & websites** (`fonctionOpen`): opens configured software, saved sites, URLs and documentation.
  * **Media download** (`fncArreraVideoDownload` via `yt_dlp`): video with audio, or audio only.
* **Web search (`etatSearch`)**:
  * **Multi-engine search** (`fncArreraSearch`): Google, Brave, DuckDuckGo, Qwant, Ecosia, Bing, Perplexity, Amazon, and in-depth search (*big search*).
* **Developer tools (`etatCodehelp`)**:
  * **CodeHelp** (`fncCodehelp`): quick access to documentation (Python, DevDocs, Microsoft, GitHub) and native Git commands (`init`, `status`, `add`, `commit`, `log`).
* **Conversation (`etatChatbot`)**:
  * Conversational exchanges and general answers.
* **Network & communication (`etatSocket`)**:
  * WebSocket server and client (`gestSocket`) to receive remote commands or talk to third-party applications (e.g. a Markdown editor).

---

## Requirements & Installation

### System Requirements
`ann-core` requires **Python 3.14 only** (`==3.14.*`) and the following system libraries:

- **Linux (Debian / Ubuntu / Mint)**:
  ```bash
  sudo apt-get update
  sudo apt-get install python3.14 python3.14-dev xclip xsel vlc libportaudio2 portaudio19-dev libsndfile1 ffmpeg git
  ```
- **Linux (Fedora)**:
  ```bash
  sudo dnf install python3.14 python3.14-devel xclip xsel vlc portaudio portaudio-devel libsndfile ffmpeg git
  ```
- **Linux (Arch Linux)**:
  ```bash
  sudo pacman -S python xclip xsel vlc portaudio libsndfile ffmpeg git
  ```
- **macOS (Homebrew)**:
  ```bash
  brew install python@3.14 portaudio libsndfile ffmpeg
  brew install --cask vlc
  ```
- **Windows**: Python 3.14 (64-bit), VLC Media Player (64-bit), FFmpeg added to `PATH`, and Visual Studio Build Tools ("Desktop development with C++") if no prebuilt wheel is available for `llama-cpp-python`.

### Installing the Python Package

```bash
# Install directly from GitHub
pip install git+https://github.com/ANN-Framework/Arrera-Neuron-Network-Core.git@version4.0

# Or install locally in editable mode
git clone -b version4.0 https://github.com/ANN-Framework/Arrera-Neuron-Network-Core.git
cd Arrera-Neuron-Network-Core
pip install -e .
```

---

## Integrating `ann-core`

### 1. Configure the assistant with `confNeuron`

All initialization goes through the [`confNeuron`](config/confNeuron.py) dataclass:

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `name` | `str` | *(required)* | Assistant name (used in prompts, responses and sockets). |
| `lang` | `str` | *(required)* | Language code (e.g. `"fr"`). |
| `bute` | `str` | *(required)* | Description of the assistant's role / purpose. |
| `createur` | `str` | *(required)* | Name of the assistant's creator. |
| `listFonction` | `List[str]` | `[]` | Descriptions of the features the assistant presents to the user. |
| `moteurderecherche` | `str` | `""` | Default search engine (`"google"`, `"duckduckgo"`, `"qwant"`, `"brave"`, etc.). |
| `etatService` | `int` (`0`/`1`) | `0` | Enables calculator, read aloud, spell checker and AI emails. |
| `etatTime` | `int` (`0`/`1`) | `0` | Enables clock, stopwatch, timer, calendar and tasks. |
| `etatOpen` | `int` (`0`/`1`) | `0` | Enables opening applications/sites and `yt_dlp` downloads. |
| `etatSearch` | `int` (`0`/`1`) | `0` | Enables multi-engine web search. |
| `etatChatbot` | `int` (`0`/`1`) | `0` | Enables conversational responses. |
| `etatApi` | `int` (`0`/`1`) | `0` | Enables weather, GPS, news, radio, translation and briefs. |
| `etatCodehelp` | `int` (`0`/`1`) | `0` | Enables developer tools and Git (`CodeHelp`). |
| `etatWork` | `int` (`0`/`1`) | `0` | Enables Arrera Work (projects, Word, Excel, Markdown). |
| `etatSocket` | `int` (`0`/`1`) | `0` | Enables the WebSocket server/client. |
| `brief_enable` | `int` (`0`/`1`) | `1` | Enables automatic briefs (morning, afternoon, evening). |
| `lienDoc` | `str` | `""` | URL of your assistant's documentation. |
| `fichierLangue` | `str` | `""` | Language phrases folder: `"language/vouvoiment/"` (formal French) or `"language/tutoiment/"` (informal French). |
| `fichierKeyword` | `str` | `""` | Keywords folder (`"keyword/"`). |
| `voiceAssistant` | `bool` | `False` | Enables voice mode (TTS / STT). |
| `ia_os_directory` | `bool` | `False` | Looks for GGUF models in the shared OS folder (`/arrera/ia_model` on Linux). |

> **Internal resources**: `language/vouvoiment/`, `language/tutoiment/` and `keyword/` are bundled with the package and resolved automatically by `librairy/resource_lib.py`, even when `ann-core` is imported from another project.

---

### 2. Complete Example (Headless Mode)

The full life cycle of [`ABrain`](brain/brain.py):

```python
from config.confNeuron import confNeuron
from brain.brain import ABrain

# 1. Create the configuration
# (bute and listFonction are in French because the assistant speaks French)
config = confNeuron(
    name="MyAssistant",
    lang="fr",
    bute="Assister l'utilisateur au quotidien",
    createur="Your Name",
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
    lienDoc="https://example.com/doc",
    fichierLangue="language/vouvoiment/",  # or "language/tutoiment/"
    fichierKeyword="keyword/",
    voiceAssistant=False,
    ia_os_directory=False,
)

# 2. Instantiate the brain and start it
brain = ABrain(config=config)
welcome_message = brain.boot()
print(f"[{config.name}]: {welcome_message}")

# 3. Interaction loop
try:
    while True:
        request = input("You > ").strip()
        if not request:
            continue

        # Process the request
        brain.neuron(request)

        # Get the output code and the response
        output_code = brain.getValeurSortie()
        output = brain.getListSortie()  # List: [main_text, extra]
        response = output[0] if output else ""

        print(f"[{config.name}] ({output_code}): {response}")

        # Code 15 = the assistant was asked to stop (shutdown has already run)
        if output_code == 15:
            break
finally:
    # Always shut down cleanly, unless code 15 already did it
    if brain.getValeurSortie() != 15:
        print(brain.shutdown())
```

#### Periodic update (`updateAssistant()`)
If you enable **sockets** (`etatSocket=1`) or **automatic briefs** (`brief_enable=1` with a GUI), call `brain.updateAssistant()` periodically, from a dedicated thread or a UI timer:

```python
if brain.updateAssistant():
    code = brain.getValeurSortie()
    output = brain.getListSortie()
    # Handle the event (brief ready, socket message received, etc.)
```

#### Output codes (`brain.getValeurSortie()`)

| Code | Meaning | Code | Meaning |
| :--- | :--- | :--- | :--- |
| `0` | No output | `13` | Spreadsheet read |
| `1` | Normal text output | `14` | Project opened |
| `3` | News output | `15` | Assistant stopped (`shutdown`) |
| `4` | Weather / temperature / GPS | `16` | File created in a project |
| `5` | Output with a GUI window | `17` | Help displayed |
| `6` | News error | `18` | Tasks / calendar summary |
| `7` | File opened | `19` | Full summary succeeded |
| `8` | File closed | `20` | Full summary failed |
| `9` | File read | `21` | Project closed |
| `10` | Project created | `22` | Radio started |
| `11` | News summary error | `23` | CodeHelp GUI opened |
| `12` | News summary succeeded | | |

---

### 3. Connect a Custom GUI (`IGestGui`)

By default, `ann-core` uses [`HeadlessGuiManager`](gestionnaire/HeadlessGuiManager.py) (`is_gui_available() -> False`).
To connect your own frontend (Tkinter, Qt, web, etc.):

1. Create a class that inherits from [`IGestGui`](gestionnaire/IGestGui.py) and implement its methods:
   - `is_gui_available() -> bool` (must return `True`)
   - `get_prompt() -> str` (GUI tools exposed to the LLM)
   - `setGUIActive(gui: str, parms=None)` / `launch_gui()` / `textOut()`
   - `activeAgenda()`, `activeTache()`, `activeHelp(texte)`, `activeMail()`
   - `active_morning_brief()`, `active_afternoon_brief()`, `active_evening_brief()`
   - `active_actu_all()`, `active_actu_main()`, `active_actu_tech()`, `active_actu_culture()`, `active_actu_sport()`, `active_actu_science()`
2. Inject your manager right after instantiating `ABrain`:

```python
gest = brain.getGestionnaire()
gest.set_gui_manager(MyGuiManager(gest))
```

`set_gui_manager(...)` updates the GUI manager and reloads the LLM system prompt (`reload_main_prompt()`).

---

### 4. Direct Access to the `gestionnaire` and Feature Modules (`gestFNC`)

You can use the internal components directly, without going through `brain.neuron(...)`:

```python
gest = brain.getGestionnaire()
fnc = gest.getGestFNC()

# Feature modules (available when the matching etat* flag is 1)
weather = fnc.getFNCMeteo()
tasks = fnc.getFNCTask()
calendar = fnc.getFNCCalendar()
clock = fnc.getFNCHorloge()
news = fnc.getFNCActu()
translation = fnc.getFNCTraduction()
work = fnc.getFNCWork()
calculator = fnc.getFNCCalculatrice()
mail = fnc.getFNCMail()

# User settings (user.json), AI and voice
user_conf = gest.getUserConf()
gest_ia = gest.getGestIA()
voice = gest.getArrVoice()

# AI status helpers on ABrain
brain.is_ia_busy()
brain.get_ia_queue_size()
brain.reload_ia()
```

### 5. Best Practices & Life Cycle

* **One `ABrain` instance per process**: running several brains at once causes audio/microphone conflicts and excessive RAM use for the GGUF model.
* **Automatic RAM management**: the local LLM is loaded on demand and unloaded automatically after inactivity.
* **Asynchronous applications (FastAPI, bots, etc.)**: `brain.neuron(...)` is blocking. Run it in a dedicated thread (e.g. `loop.run_in_executor(...)` or `threading.Thread`) and protect concurrent calls with a `threading.Lock`.
* **Clean shutdown**: always call `brain.shutdown()` in a `try...finally` block or when the process stops, to unload the LLM, close the sockets and save the history.

---

## Project Architecture

```text
ArreraNeuronNetwork/
├── brain/               # Central controller (ABrain): boot, routing, updateAssistant, shutdown
├── config/              # confNeuron dataclass, name-day/holiday data (listFete.json), update checker
├── fnc/                 # Headless feature modules (weather, calendar, tasks, work, mail, radio, etc.)
├── gestionnaire/        # Central container (gestionnaire), IGestGui contract, HeadlessGuiManager,
│                        # gestIA, gestFNC, gestNeuron, gestMemoire, gestSession, gestHistorique,
│                        # gestUserSetting, gestLangue, gestKeyword, gestSocket, gestSTR
├── instruction_ia/      # Specialized system prompts (memory deduplication, emails, spelling)
├── keyword/             # Trigger keywords for socket/interface commands
├── language/            # Language and personality files (vouvoiment/ and tutoiment/)
├── librairy/            # Low level: GGUF loading (ArreraIALoad), model download & recommendation
│                        # (model_downloader), voice (arrera_voice), in-memory sounds (audio_data),
│                        # WebSocket, OS detection, resource resolution (resource_lib)
├── neuron/              # Routing layer: core_neuron (deterministic), IARouter (LLM tool calling),
│                        # interface and markdown (socket message handling)
├── objet/               # Objects used by fnc/ (Word/ODT, Excel, yt-dlp, Git, docs)
├── src/                 # Demo console entry point (launched by main.py)
├── test_file/           # Manual functional test scripts
└── tests/               # Automated unit tests (unittest)
```

---

## Running the Console Demo & Tests

Run these commands from the repository root, after `pip install -e .`:

```bash
# Start the demo assistant in console (headless) mode
python main.py

# Automated unit tests
python -m unittest discover tests

# Manual functional tests (no GUI)
python test_file/test-fnc.py            # Feature modules (fnc/)
python test_file/test-user-setting.py   # Reading/writing user settings
python test_file/test-voice.py          # Speech synthesis and recognition
```

---

## License

Copyright (C) 2023-2026 Baptiste Pauchet

This project is distributed under the **GNU AGPL v3 or later** (`AGPL-3.0-or-later`). The full text in [LICENSE](./LICENSE) is the only binding version. In short:

- You may use, modify and redistribute this project, including commercially.
- If you distribute a modified version or an application based on this project, you must provide its source code under the same license.
- If users interact with your modified version over a network, you must also offer them its source code.

**Commercial license**: for uses that are incompatible with the AGPL, a separate license can be requested from the author.

Dependencies, and the AI models and voices downloaded from their official repositories, remain subject to their own licenses.

---

## Useful Links

- **Official Tkinter frontend**: [Arrera-Neuron-Network-Tkinter (`ann-tkinter`)](https://github.com/ANN-Framework/Arrera-Neuron-Network-Tkinter)
- **French version**: [readme.md](./readme.md)
- **Developer guide (French)**: [AGENTS.md](./AGENTS.md)
