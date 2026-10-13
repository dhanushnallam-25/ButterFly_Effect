# 🦋 Butterfly Effect: Island Survival (Final Optimized Edition)

> **Agent-Based AI Survival Simulation with Delayed Consequence Modeling & Manual A\* Pathfinding**  
> Built with **Python 3.10+**, **Mesa 2.x**, and **Solara**.

---

## 📖 Project Overview

**Butterfly Effect: Island Survival** simulates the unpredictable cascades of human choices in an isolated ecosystem. Stranded on an uncharted island after a violent shipwreck, the player must explore through fog-of-war, manage critical survival stats (Health, Energy, Hunger, Thirst), and repair a rescue transmitter before the final hurricane arrives.

Every meaningful interaction triggers a **Butterfly Effect**—a delayed consequence that dynamically alters terrain passable status, storm intensity, resource spawns, or NPC relations.

---

## 🗂️ Clean Project Directory Structure

```
Project_Final_Optimized/
├── app.py                   # Solara reactive web entry point with 2-Tab Navigation
├── requirements.txt         # Minimal production dependencies (mesa, solara, pytest)
├── README.md                # Comprehensive documentation & setup instructions
├── Dockerfile               # Production container build definition
├── Procfile                 # PaaS process manager command
├── render.yaml              # Cloud deployment blueprint
├── pytest.ini               # Pytest configuration
├── conftest.py              # Root test fixtures
│
├── ai/                      # Artificial Intelligence & Algorithms
│   ├── __init__.py
│   ├── astar.py             # Pure Python A* pathfinding (Manhattan / Euclidean)
│   ├── decision_engine.py   # Heuristic utility-based NPC & hint engine
│   └── ai_adviser.py        # Contextual recommendation engine
│
├── game/                    # Simulation & Rule Coordinators
│   ├── __init__.py
│   ├── game_controller.py   # Main turn coordinator and action dispatcher
│   ├── game_rules.py        # Difficulty presets (Easy / Medium / Hard)
│   ├── consequence_engine.py# Butterfly Effect trigger tracking & queue
│   └── mission_manager.py   # 5-stage quest state progression
│
├── model/                   # Mesa 2.x Agent-Based Architecture
│   ├── __init__.py
│   ├── island_model.py      # Authoritative Mesa Model & turn-stepping logic
│   ├── agents.py            # PlayerAgent, AnimalAgent, NPCAgent definitions
│   └── world_entities.py    # Multi-island terrain layouts & world objects
│
├── ui/                      # Solara Presentation Layer
│   ├── __init__.py
│   ├── components.py        # Stats HUD, Island Grid, D-pad, Inventory, Logs
│   ├── styles.py            # Cyberpunk/Hackathon color palette & CSS tokens
│   ├── about_us.webp        # 3D glowing butterfly logo asset (115 KB)
│   └── matrix_grid.webp     # Perspective matrix wireframe grid asset (81 KB)
│
└── tests/                   # 100% Automated Test Suite
    ├── __init__.py
    ├── test_astar.py        # A* path validity, obstacles & unreachable targets
    ├── test_movement.py     # Grid boundaries, terrain blocking & turn consumption
    ├── test_consequences.py  # Butterfly triggers, delayed turns & state cascades
    ├── test_missions.py     # 5-stage beacon activation sequence
    └── test_resources.py    # Health, energy, food, water, medicine depletion
```

---

## 🧭 Interface Overview (Two Clear Tabs)

The user interface is organized into two dedicated, intuitive tabs accessible from the top navigation bar at all times:

### Tab 1: `🎮 Island Survival Game`
- **Setup State**: Choose between 3 diverse island maps (*Jungle Shore*, *Rocky Highlands*, *Delta Marshlands*) and 3 difficulty settings (*Easy*, *Medium*, *Hard*).
- **Active Simulation**:
  - **Left Panel (210px)**: Real-time Health, Energy, Hunger, Thirst meters, weather forecast, and remaining turn countdown.
  - **Center Viewport (Flex)**: Interactive 20×20 island grid with dynamic fog-of-war, player character, animal roaming, and visual A* path hints.
  - **Right Panel (220px)**: Direction pad, nearby object interaction buttons (Eat, Drink, Medicine, Rest, AI Hint), and the live **Butterfly Effect Decision Log**.
  - **Background**: Solid obsidian void with subtle ambient light (**Zero grid lines behind tiles** to ensure maximum contrast and visibility).

### Tab 2: `📖 How to Play & Lore`
- **Island Lore & Mechanics**: Background story and explanation of chaos theory mechanics.
- **Controls Reference**: Complete keyboard and mouse cheat sheet (WASD / Arrows / H / P / Enter).
- **5-Stage Mission Guide**: Step-by-step quest checklist from recovering the battery to extraction.
- **Consequences Chart**: Detailed explanation of delayed environmental consequences.

---

## ⌨️ Controls Cheat Sheet

| Input | Action |
|---|---|
| `W` / `↑` | Move character Up (North) |
| `S` / `↓` | Move character Down (South) |
| `A` / `←` | Move character Left (West) |
| `D` / `→` | Move character Right (East) |
| `H` | Request dynamic AI Hint (A* calculation) |
| `P` / `Space` | Pause or Resume simulation turn timer |
| `Enter` | Start game from the setup screen |
| `Mouse Click` | Click adjacent tile to move, or click distant tile to plot A* path |

---

## 🚀 Running the Project

### Prerequisites
- Python 3.10, 3.11, or 3.12 installed.

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Launch the Web Application
```bash
python -m solara run app.py
```
Open your browser to:
```
http://localhost:8765
```

---

## 🧪 Running Automated Tests

All core algorithms (A* search, turn consumption, resource decay, delayed consequence triggers) are fully tested:

```bash
pytest tests/
```

Expected output:
```
============================== 77 passed, 1 skipped in 1.4s ==============================
```

---

## 💡 Important Design Decisions

1. **Pure Python A\* Implementation**: Implemented from first principles in `ai/astar.py` with zero heavy binary dependencies, ensuring fast execution and complete cross-platform portability.
2. **Authoritative State Separation**: Mesa 2.x handles all game logic and state deterministically. Solara acts purely as a reactive view layer.
3. **Optimized Asset Pipeline**: Stripped all redundant scratch and uncompressed image files, leaving only `about_us.webp` (115 KB) and `matrix_grid.webp` (81 KB) for minimal bundle size and instantaneous loading.
