# Butterfly Effect: Island Survival

## 🦋 Every Choice Changes Your Future

A complete AI-driven island survival game built with **Python**, **Mesa**, **Solara**, and **A\* pathfinding**.

---

## 🚀 Quick Start (Windows / VS Code)

### Prerequisites
- Python 3.10 or 3.11 (tested on 3.11.9)
- Internet connection (for initial dependency install)

### Setup

```powershell
# 1. Open a terminal in the butterfly_effect_game directory
cd butterfly_effect_game

# 2. Create and activate virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 3. Install dependencies
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

# 4. Run tests
python -m pytest tests/ -q

# 5. Launch the game
python -m solara run app.py
```

The game will open at **http://localhost:8765** in your browser.

---

## 🎮 Controls

| Key | Action |
|-----|--------|
| W / ↑ | Move Up |
| S / ↓ | Move Down |
| A / ← | Move Left |
| D / → | Move Right |
| H | Request AI Help (A* path & decision advice) |
| Space | Wait turn (+5 Energy) |
| P | Pause / Resume |
| X | Toggle A* Auto-Simulation |
| Click grid cell | Move to adjacent or show A* path |
| Click nearby object button | Interact |

On-screen direction pad, action buttons (Drink, Eat, Medicine, Wait, AI Help), and **A* Simulation buttons** (Auto-Run, 1 Step) are always available.


---

## 🗺️ Gameplay

### Objective
Repair and activate the rescue beacon before the storm arrives.

### Mission Stages
1. 🗺️ **Explore** the island
2. ⛺ **Find** the abandoned camp (rest and collect map)
3. 🔋 **Collect** a battery (usually hidden in a cave)
4. 🪵 **Gather** 2 wood to repair the beacon frame
5. 📡 **Activate** the rescue beacon
6. 🚁 **Rescued!**

### Survival Resources
- ❤️ Health — reaches zero = defeat
- ⚡ Energy — needed for movement and actions
- 🍖 Hunger — increases over time; high hunger damages health
- 💧 Thirst — increases faster than hunger; dehydration is lethal

### The Butterfly Effect
Certain decisions create **delayed consequences**:
- Cut a tree → gain wood now, but storm may expose the clearing later
- Help an injured NPC (costs medicine) → they deliver supplies later
- Disturb wildlife → they may block paths or become aggressive

Watch the **🦋 Butterfly Effect panel** to see your decision chains.

---

## 🧪 Tests

```powershell
python -m pytest tests/ -v
```

| Test file | Coverage |
|-----------|----------|
| `test_astar.py` | A* pathfinding (13 tests) |
| `test_movement.py` | Movement, resources, pause/restart |
| `test_consequences.py` | Consequence engine (14 tests) |
| `test_missions.py` | Mission progression, win/lose |
| `test_resources.py` | Resource management |

---

## 🏗️ Architecture

```
butterfly_effect_game/
├── app.py                   # Solara entry point
├── requirements.txt
├── model/
│   ├── island_model.py      # Mesa Model (authoritative world state)
│   ├── agents.py            # PlayerAgent, WildlifeAgent
│   └── world_entities.py    # Terrain, objects, 3 island layouts
├── game/
│   ├── game_controller.py   # Mediates player actions
│   ├── game_rules.py        # Difficulty config, constants
│   └── consequence_engine.py # Butterfly Effect engine
├── ai/
│   ├── astar.py             # Manual A* implementation
│   └── decision_engine.py   # Utility-function based AI hints
├── ui/
│   ├── components.py        # Solara components
│   └── styles.py            # CSS design system
└── tests/                   # pytest test suite
```

### AI Concepts Demonstrated

1. **A\* Pathfinding**: `f(n) = g(n) + h(n)` with Manhattan heuristic, OPEN heap, CLOSED set
2. **Utility-based Decision Making**: `U(a) = Reward(a) - λ×Risk(a) - μ×ResourceCost(a)`
3. **Agent-based Simulation**: Mesa PlayerAgent + WildlifeAgent with patrol/flee/aggressive states
4. **Delayed Consequence Reasoning**: DecisionRecord → ScheduledEvent → conditional triggering
5. **Fog of War**: Unexplored cells hidden until player explores nearby cells

---

## 🌍 Island Layouts

| Layout | Description |
|--------|-------------|
| 🌴 Jungle Shore | Lush jungle with sandy coast and hidden cave |
| 🏔️ Rocky Highlands | Rugged terrain with caves and muddy passes |
| 🌿 Delta Marshlands | Maze of muddy waterways and mangroves |

---

## ⚠️ Troubleshooting

**Solara won't start:**
```powershell
python -m pip install --upgrade solara
python -m solara run app.py --port 8765
```

**Mesa import error:**
```powershell
python -m pip install "mesa>=2.0.0,<3.0.0"
```

**Keyboard not working:**
- Click anywhere on the game grid first to focus the browser tab
- Use the on-screen direction pad buttons as an alternative

**Tests failing:**
```powershell
python -m pytest tests/ -v --tb=short
```

---

## 🌐 Cloud Deployment Guide

This project is configured for 1-click cloud deployment with `Dockerfile`, `Procfile`, and `render.yaml`.

### Option 1: Render (Recommended — Free & Easiest)
1. Push this repository to your GitHub account using **GitHub Desktop**.
2. Go to [Render.com](https://render.com) and sign in.
3. Click **New +** → **Web Service**.
4. Connect your GitHub repository (`butterfly-effect-island-survival`).
5. Render will automatically detect the settings from `render.yaml`:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `solara run app.py --host 0.0.0.0 --port $PORT --no-open`
6. Click **Deploy Web Service**. Your live URL will be ready in 2 minutes!

### Option 2: Railway
1. Go to [Railway.app](https://railway.app).
2. Click **New Project** → **Deploy from GitHub repo**.
3. Railway automatically detects the `Procfile` and `requirements.txt`.
4. Add a public domain in service settings.

### Option 3: Hugging Face Spaces
1. Create a new Space on [Hugging Face](https://huggingface.co/spaces).
2. Choose **Docker** SDK.
3. Push or upload these files to your Hugging Face Space repository.
4. Hugging Face builds the included `Dockerfile` and runs your app automatically.

### Option 4: Docker (Local / VPS)
```bash
# Build the Docker image
docker build -t butterfly-effect-game .

# Run the container
docker run -p 8765:8765 butterfly-effect-game
```
Access at `http://localhost:8765`.

---

## 🖥️ How to Use with GitHub Desktop

1. Open **GitHub Desktop**.
2. Click **File** → **Add Local Repository...** (or press `Ctrl + O`).
3. Browse and select this folder:
   `C:\Users\DHANUSH\Documents\FAI_messproj\butterfly_effect_game`
4. Click **Add Repository**.
5. Click **Publish repository** to push it directly to your GitHub account!

---

## 📋 Project Info

- **Subject**: Foundations of AI
- **Technology**: Python 3.11, Mesa 2.x, Solara 1.x, NumPy, pytest
- **Author**: Butterfly Effect Game Team
