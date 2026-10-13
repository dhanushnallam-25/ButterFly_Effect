"""
Main Solara application entry-point for Butterfly Effect: Island Survival.

Run with:  python -m solara run app.py
"""
from __future__ import annotations
import solara
import solara.lab
from typing import Optional

from game.game_controller import GameController
from game.game_rules import DIFFICULTIES, MissionStage
from model.world_entities import get_all_layout_ids, LAYOUTS
from ui.components import (
    StatsPanel, InventoryPanel, ObjectiveBanner, EventLog,
    DirectionPad, InteractionPanel, ButterflyPanel, IslandGrid,
    VictoryScreen, DefeatScreen,
)
from ui.styles import GLOBAL_CSS, COLORS, get_butterfly_logo_data_uri, _GRID_BG_URI

# ─────────────────────────────────────────────────────────────────────────────
# Global reactive state
# ─────────────────────────────────────────────────────────────────────────────

# Screen: "menu" | "game" | "instructions"
screen        = solara.reactive("menu")
difficulty    = solara.reactive("medium")
layout_id     = solara.reactive("jungle_shore")
controller    = solara.reactive(None)          # GameController instance
hint_text     = solara.reactive("")
ai_hint_visible = solara.reactive(False)
is_simulating = solara.reactive(False)         # A* autonomous simulation active
tick          = solara.reactive(0)             # incremented to force re-render
key_input     = solara.reactive("")            # keyboard/click action channel


def _refresh():
    tick.set(tick.value + 1)


import threading
import time

_sim_stop_event = threading.Event()
_sim_thread_lock = threading.Lock()
_sim_active = False

def stop_simulation():
    """Immediately and reliably stops any active simulation loop."""
    _sim_stop_event.set()
    is_simulating.set(False)
    _refresh()

def start_simulation():
    """Starts autonomous A* simulation loop if a game is currently active."""
    if controller.value and controller.value.model.state == "playing":
        _sim_stop_event.clear()
        is_simulating.set(True)
        _refresh()
        run_simulation_loop()

def toggle_simulation():
    if is_simulating.value:
        stop_simulation()
    else:
        start_simulation()

def run_simulation_loop():
    global _sim_active
    with _sim_thread_lock:
        if _sim_active:
            return  # Prevent multiple concurrent worker threads
        _sim_active = True
        _sim_stop_event.clear()

    def _worker():
        global _sim_active
        try:
            while not _sim_stop_event.is_set() and is_simulating.value:
                gc = controller.value
                if gc is None or gc.model.state != "playing" or not gc.model.player.is_alive():
                    break
                gc.step_simulation()
                _refresh()
                # Fast interruptible wait: immediately exits on stop_simulation()
                if _sim_stop_event.wait(timeout=0.35):
                    break
        finally:
            with _sim_thread_lock:
                _sim_active = False
            is_simulating.set(False)
            _refresh()

    threading.Thread(target=_worker, daemon=True).start()

def handle_simulate_step():
    if is_simulating.value:
        stop_simulation()
    if controller.value and controller.value.model.state == "playing":
        controller.value.step_simulation()
        _refresh()




# ─────────────────────────────────────────────────────────────────────────────
# Keyboard handler — JavaScript injection for WASD / Arrow keys
# ─────────────────────────────────────────────────────────────────────────────

import base64

KEYBOARD_RAW_JS = """
(function() {
    function attachIslandKeys() {
        if (window._islandKeyHandler) {
            window.removeEventListener('keydown', window._islandKeyHandler, true);
            document.removeEventListener('keydown', window._islandKeyHandler, true);
        }
        window._islandKeyHandler = function(e) {
            var tag = (e.target && e.target.tagName) ? e.target.tagName.toUpperCase() : '';
            if (tag === 'INPUT' || tag === 'TEXTAREA' || (e.target && e.target.isContentEditable)) {
                return;
            }

            var k = (e.key || '').toLowerCase();
            var c = e.code || '';
            var dir = null;

            if (k === 'arrowup' || k === 'up' || k === 'w' || c === 'ArrowUp' || c === 'KeyW') {
                dir = 'up';
            } else if (k === 'arrowdown' || k === 'down' || k === 's' || c === 'ArrowDown' || c === 'KeyS') {
                dir = 'down';
            } else if (k === 'arrowleft' || k === 'left' || k === 'a' || c === 'ArrowLeft' || c === 'KeyA') {
                dir = 'left';
            } else if (k === 'arrowright' || k === 'right' || k === 'd' || c === 'ArrowRight' || c === 'KeyD') {
                dir = 'right';
            }

            if (dir) {
                e.preventDefault();
                e.stopPropagation();
                var btn = document.querySelector('.btn-move-' + dir);
                if (btn) {
                    btn.click();
                }
                return;
            }

            if (k === 'enter') {
                var sb = document.querySelector('.btn-start-game');
                if (sb) {
                    e.preventDefault();
                    sb.click();
                    return;
                }
            }

            if (k === 'h' || c === 'KeyH') {
                var hb = document.querySelector('.btn-action-help') || document.querySelector('.btn-action-hint');
                if (hb) { e.preventDefault(); hb.click(); }
            } else if (k === 'p' || c === 'KeyP') {
                var pb = document.querySelector('.btn-action-pause');
                if (pb) { e.preventDefault(); pb.click(); }
            } else if (k === '1' || c === 'Digit1') {
                var eb = document.querySelector('.btn-action-eat');
                if (eb) { e.preventDefault(); eb.click(); }
            } else if (k === '2' || c === 'Digit2') {
                var db = document.querySelector('.btn-action-drink');
                if (db) { e.preventDefault(); db.click(); }
            } else if (k === '3' || c === 'Digit3') {
                var mb = document.querySelector('.btn-action-medicine');
                if (mb) { e.preventDefault(); mb.click(); }
            } else if (k === ' ' || c === 'Space') {
                var wb = document.querySelector('.btn-action-wait');
                if (wb) { e.preventDefault(); wb.click(); }
            } else if (k === 'e' || c === 'KeyE') {
                var ib = document.querySelector('.btn-interact-first');
                if (ib) { e.preventDefault(); ib.click(); }
            } else if (k === 'x' || c === 'KeyX') {
                var sb = document.querySelector('.btn-action-simulate');
                if (sb) { e.preventDefault(); sb.click(); }
            }
        };

        window.addEventListener('keydown', window._islandKeyHandler, true);
        document.addEventListener('keydown', window._islandKeyHandler, true);
    }

    window.onGridCellClick = function(x, y) {
        var pCell = document.querySelector('.grid-cell-player');
        if (pCell) {
            var px = parseInt(pCell.getAttribute('data-x'), 10);
            var py = parseInt(pCell.getAttribute('data-y'), 10);
            if (x === px + 1 && y === py) {
                var b = document.querySelector('.btn-move-right'); if (b) b.click();
            } else if (x === px - 1 && y === py) {
                var b = document.querySelector('.btn-move-left'); if (b) b.click();
            } else if (x === px && y === py + 1) {
                var b = document.querySelector('.btn-move-up'); if (b) b.click();
            } else if (x === px && y === py - 1) {
                var b = document.querySelector('.btn-move-down'); if (b) b.click();
            }
        }
    };

    window.attachIslandKeys = attachIslandKeys;
    attachIslandKeys();
})();
"""

_KEYBOARD_B64 = base64.b64encode(KEYBOARD_RAW_JS.encode("utf-8")).decode("ascii")

KEYBOARD_INJECT_HTML = (
    f'<img src="data:image/unknown;base64,00" style="display:none;" '
    f'onerror="try{{if(window.attachIslandKeys){{window.attachIslandKeys();}}else{{var s=document.createElement(\'script\');s.textContent=atob(\'{_KEYBOARD_B64}\');document.head.appendChild(s);}}}}catch(e){{}}">'
)


# ─────────────────────────────────────────────────────────────────────────────
# Menu screen
# ─────────────────────────────────────────────────────────────────────────────

@solara.component
def MenuScreen():
    def start_game():
        stop_simulation()
        gc = GameController(
            layout_id=layout_id.value,
            difficulty=difficulty.value,
            seed=42,
        )
        controller.set(gc)
        screen.set("game")

    def start_game_simulation():
        stop_simulation()
        gc = GameController(
            layout_id=layout_id.value,
            difficulty=difficulty.value,
            seed=42,
        )
        controller.set(gc)
        screen.set("game")
        start_simulation()

    def show_instructions():
        screen.set("instructions")

    butterfly_logo = get_butterfly_logo_data_uri()

    with solara.Column(
        style=(
            f"min-height:100vh; align-items:center; padding:24px 32px 60px 32px; width:100%; "
            f"background-color:{COLORS['bg_primary']}; "
            f"background-image:radial-gradient(circle at 12% 18%, rgba(124,58,237,0.30) 0%, transparent 50%), "
            f"radial-gradient(circle at 88% 45%, rgba(192,38,212,0.22) 0%, transparent 50%), "
            f"url('{_GRID_BG_URI}'); "
            f"background-size:100% 100%, 100% 100%, cover; "
            f"background-repeat:no-repeat; background-position:center center; background-attachment:fixed;"
        ),
        gap="0px",
    ):
        # ── 2-Column Hero Section (matching Screenshot 2026-10-12 024406) ──
        with solara.Row(
            style="width:100%; max-width:1280px; align-items:flex-start; justify-content:space-between; gap:48px; margin-top:32px; background:transparent !important;",
        ):
            # ── Left Column: Headline, Lore, Settings, Actions ──
            with solara.Column(style="flex:1.2; max-width:680px; background:transparent !important;"):
                solara.HTML(
                    tag="div",
                    style="margin-bottom:20px;",
                    unsafe_innerHTML=f"""
                    <div style="font-family:'Kode Mono','Rajdhani',sans-serif; font-size:54px; font-weight:900; line-height:1.1; letter-spacing:3px;
                        background:linear-gradient(135deg,#c084fc,#22d3ee,#f59e0b);
                        -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text;">
                        <br>BUTTERFLY EFFECT
                    </div>
                    <div style="font-family:'Kode Mono','Rajdhani',sans-serif; font-size:20px; font-weight:700; letter-spacing:4px; color:{COLORS['text_secondary']}; margin-top:6px; text-transform:uppercase;">
                        ISLAND SURVIVAL
                    </div>
                    <div style="color:#cbd5e1; font-size:15px; line-height:1.75; margin-top:18px;">
                        <p style="margin-bottom:12px;">Stranded on a mysterious island after a storm destroys your boat, you must explore, gather resources, and repair a rescue beacon before the final storm arrives.</p>
                        <p style="margin-bottom:16px;">Beware: decisions you make now will echo through time. Cut a tree, and expose yourself to danger. Help a stranger, and receive unexpected aid.</p>
                        <div style="display:flex; align-items:center; gap:12px; margin-top:16px; margin-bottom:20px;">
                            <div style="height:2px; width:48px; background:#ffffff;"></div>
                            <span style="font-family:'Kode Mono',sans-serif; font-size:11px; font-weight:700; letter-spacing:3px; text-transform:uppercase; color:#ffffff;">THE METRICS OF CHAOS</span>
                        </div>
                    </div>
                    """,
                )

                # Game Settings (glass card)
                with solara.Column(style=f"background:rgba(13,17,29,0.85); border:1px solid rgba(255,255,255,0.12); border-radius:12px; padding:18px 22px; width:100%; max-width:560px; backdrop-filter:blur(16px); margin-bottom:24px; box-shadow:0 8px 32px rgba(0,0,0,0.5);"):
                    solara.Text("GAME SETTINGS", style=f"font-weight:700; font-size:12px; letter-spacing:2px; color:{COLORS['accent_cyan']}; margin-bottom:12px;")

                    solara.Text("Difficulty:", style=f"font-size:13px; color:{COLORS['text_secondary']}; margin-bottom:6px;")
                    with solara.Row(style="gap:8px; margin-bottom:12px;"):
                        for diff_name, diff_cfg in DIFFICULTIES.items():
                            selected = difficulty.value == diff_name
                            style = (
                                f"background:linear-gradient(135deg,#7c3aed,#a855f7); border:2px solid #a855f7; border-radius:8px; color:#fff; padding:7px 16px; font-size:13px; font-weight:600; cursor:pointer;"
                                if selected else
                                f"background:{COLORS['bg_card']}; border:1px solid {COLORS['border']}; border-radius:8px; color:{COLORS['text_secondary']}; padding:7px 16px; font-size:13px; cursor:pointer;"
                            )
                            solara.Button(diff_cfg.label, on_click=lambda d=diff_name: difficulty.set(d), style=style)

                    solara.Text("Island:", style=f"font-size:13px; color:{COLORS['text_secondary']}; margin-bottom:6px;")
                    with solara.Row(style="gap:8px; flex-wrap:wrap;"):
                        for lid in get_all_layout_ids():
                            selected = layout_id.value == lid
                            lay = LAYOUTS[lid]
                            style = (
                                f"background:linear-gradient(135deg,#1a4731,#10b981); border:2px solid #10b981; border-radius:8px; color:#fff; padding:6px 12px; font-size:12px; font-weight:600; cursor:pointer;"
                                if selected else
                                f"background:{COLORS['bg_card']}; border:1px solid {COLORS['border']}; border-radius:8px; color:{COLORS['text_secondary']}; padding:6px 12px; font-size:12px; cursor:pointer;"
                            )
                            solara.Button(lay.name, on_click=lambda l=lid: layout_id.set(l), style=style)

                # CTA buttons
                with solara.Row(style="gap:14px; align-items:center; margin-top:8px; margin-bottom:20px; flex-wrap:wrap;"):
                    solara.Button(
                        "🚀 Start Game (Press Enter)",
                        on_click=start_game,
                        classes=["btn-start-game"],
                        style=f"background:linear-gradient(135deg,#7c3aed,#a855f7); border:2px solid #c084fc; box-shadow:0 0 25px rgba(168,85,247,0.5); border-radius:12px; color:#fff; padding:18px 36px; font-size:17px; font-weight:700; cursor:pointer; letter-spacing:1px; min-height:60px;",
                    )
                    solara.Button(
                        "🤖 A* Auto-Simulation",
                        on_click=start_game_simulation,
                        classes=["btn-start-simulation"],
                        style=f"background:linear-gradient(135deg,#0284c7,#06b6d4); border:2px solid #38bdf8; box-shadow:0 0 25px rgba(6,182,212,0.45); border-radius:12px; color:#fff; padding:18px 28px; font-size:16px; font-weight:700; cursor:pointer; min-height:60px;",
                    )
                    solara.Button(
                        "📖 Instructions",
                        on_click=show_instructions,
                        style=f"background:rgba(19,24,38,0.85); border:1px solid rgba(255,255,255,0.15); border-radius:12px; color:{COLORS['text_primary']}; padding:18px 24px; font-size:15px; font-weight:600; cursor:pointer; min-height:60px; backdrop-filter:blur(10px);",
                    )

            # ── Right Column: 3D Glitch Butterfly (about_us.webp) ──
            with solara.Column(style="flex:1; max-width:540px; align-items:center; justify-content:center; padding-top:20px; background:transparent !important;"):
                if butterfly_logo:
                    solara.HTML(
                        tag="div",
                        style="width:100%; display:flex; justify-content:center; align-items:center; position:relative;",
                        unsafe_innerHTML=f"""
                        <div style="position:relative; width:480px; max-width:100%; aspect-ratio:1; display:flex; align-items:center; justify-content:center;">
                            <div style="position:absolute; width:380px; height:380px; border-radius:50%; background:radial-gradient(circle, rgba(168,85,247,0.35) 0%, transparent 70%); filter:blur(50px); pointer-events:none;"></div>
                            <img src="{butterfly_logo}" style="width:100%; height:auto; max-height:500px; object-fit:contain; filter:drop-shadow(0 0 50px rgba(168,85,247,0.65)); position:relative; z-index:2;" alt="Butterfly Effect" />
                        </div>
                        """,
                    )






# ─────────────────────────────────────────────────────────────────────────────
# Instructions screen
# ─────────────────────────────────────────────────────────────────────────────

@solara.component
def InstructionsScreen():
    with solara.Column(
        style=f"min-height:100vh; padding:40px; align-items:center;",
    ):
        solara.HTML(
            tag="div",
            style=f"max-width:700px; width:100%; background:{COLORS['bg_panel']}; border:1px solid {COLORS['border']}; border-radius:14px; padding:32px;",
            unsafe_innerHTML=f"""
                <h2 style='font-family:Rajdhani,sans-serif; font-size:32px; font-weight:700; letter-spacing:3px; color:{COLORS["accent_cyan"]}; margin-bottom:20px;'>📖 HOW TO PLAY</h2>

                <h3 style='color:{COLORS["accent_green"]}; margin-bottom:8px;'>🎯 Objective</h3>
                <p style='color:{COLORS["text_secondary"]}; margin-bottom:16px; line-height:1.7;'>
                Find the radio beacon, collect a battery, repair it with 2 wood, then activate it before the timer runs out.
                </p>

                <h3 style='color:{COLORS["accent_green"]}; margin-bottom:8px;'>⌨️ Controls</h3>
                <table style='color:{COLORS["text_secondary"]}; border-collapse:collapse; width:100%; margin-bottom:16px;'>
                    <tr><td style='padding:4px 12px; border:1px solid {COLORS["border"]};'>WASD / Arrow Keys</td><td style='padding:4px 12px; border:1px solid {COLORS["border"]};'>Move character</td></tr>
                    <tr><td style='padding:4px 12px; border:1px solid {COLORS["border"]};'>H</td><td style='padding:4px 12px; border:1px solid {COLORS["border"]};'>Request AI Help (A* & Decision Engine)</td></tr>
                    <tr><td style='padding:4px 12px; border:1px solid {COLORS["border"]};'>Space</td><td style='padding:4px 12px; border:1px solid {COLORS["border"]};'>Wait turn</td></tr>
                    <tr><td style='padding:4px 12px; border:1px solid {COLORS["border"]};'>P</td><td style='padding:4px 12px; border:1px solid {COLORS["border"]};'>Pause / Resume</td></tr>
                    <tr><td style='padding:4px 12px; border:1px solid {COLORS["border"]};'>Direction Pad buttons</td><td style='padding:4px 12px; border:1px solid {COLORS["border"]};'>On-screen movement</td></tr>
                    <tr><td style='padding:4px 12px; border:1px solid {COLORS["border"]};'>Click nearby object</td><td style='padding:4px 12px; border:1px solid {COLORS["border"]};'>Interact with it</td></tr>
                    <tr><td style='padding:4px 12px; border:1px solid {COLORS["border"]};'>Click grid cell</td><td style='padding:4px 12px; border:1px solid {COLORS["border"]};'>Move or find path</td></tr>
                </table>

                <h3 style='color:{COLORS["accent_green"]}; margin-bottom:8px;'>🦋 Butterfly Effect</h3>
                <p style='color:{COLORS["text_secondary"]}; margin-bottom:8px; line-height:1.7;'>
                Certain actions create delayed consequences. Cutting a tree gains wood now but may expose the area to a storm later.
                Helping an injured NPC costs medicine now but earns supplies later.
                All decisions are recorded in the <strong style='color:{COLORS["accent_purple"]};'>Butterfly Effect panel</strong>.
                </p>

                <h3 style='color:{COLORS["accent_green"]}; margin-bottom:8px;'>📋 Mission Stages</h3>
                <ol style='color:{COLORS["text_secondary"]}; line-height:1.9; padding-left:20px; margin-bottom:16px;'>
                    <li>Explore the island and find the abandoned camp</li>
                    <li>Collect a battery (usually hidden in a cave)</li>
                    <li>Gather 2 wood to repair the beacon frame</li>
                    <li>Reach the radio beacon and repair + activate it</li>
                    <li>Survive until rescue arrives!</li>
                </ol>

                <h3 style='color:{COLORS["accent_amber"]}; margin-bottom:8px;'>⚠️ Survival Tips</h3>
                <ul style='color:{COLORS["text_secondary"]}; line-height:1.8; padding-left:20px;'>
                    <li>Watch your hunger and thirst — they drain health over time</li>
                    <li>Rest at camps to recover energy</li>
                    <li>Use the AI Hint button when stuck</li>
                    <li>Hazard zones (red glow) deal damage — avoid or prepare</li>
                    <li>The A* path (blue border) shows the optimal route</li>
                </ul>
            """,
        )
        solara.Button(
            "← Back to Menu",
            on_click=lambda: screen.set("menu"),
            style=f"margin-top:20px; background:{COLORS['bg_card']}; border:1px solid {COLORS['border']}; border-radius:8px; color:{COLORS['text_primary']}; padding:10px 24px; font-size:14px; cursor:pointer;",
        )


# ─────────────────────────────────────────────────────────────────────────────
# Main game screen (exact original 3-column layout and positions)
# ─────────────────────────────────────────────────────────────────────────────

@solara.component
def GameScreen():
    _ = tick.value
    gc: GameController = controller.value
    if gc is None:
        screen.set("menu")
        return

    model = gc.model
    state = model.state

    # ── Dispatch actions ──────────────────────────────────────────────────

    def handle_move(direction: str):
        stop_simulation()
        if not model.player.is_alive() or model.state != "playing":
            return
        gc.move(direction)
        _refresh()

    def handle_cell_click(x: int, y: int):
        stop_simulation()
        if not model.player.is_alive() or model.state != "playing":
            return
        px, py = model.player.x, model.player.y
        if abs(x - px) + abs(y - py) <= 1:
            gc.move_to_cell(x, y)
        else:
            gc.suggest_route((x, y))
        _refresh()

    def handle_interact(obj_id: str):
        stop_simulation()
        if not model.player.is_alive() or model.state != "playing":
            return
        gc.interact(obj_id)
        _refresh()

    def handle_eat():
        stop_simulation()
        if not model.player.is_alive() or model.state != "playing":
            return
        gc.eat()
        _refresh()

    def handle_drink():
        stop_simulation()
        if not model.player.is_alive() or model.state != "playing":
            return
        gc.drink()
        _refresh()

    def handle_medicine():
        stop_simulation()
        if not model.player.is_alive() or model.state != "playing":
            return
        gc.apply_medicine()
        _refresh()

    def handle_wait():
        stop_simulation()
        if not model.player.is_alive() or model.state != "playing":
            return
        gc.wait_turn()
        _refresh()

    def handle_hint():
        h = gc.get_ai_hint()
        hint_text.set(h)
        ai_hint_visible.set(True)
        _refresh()

    def handle_path(target: Tuple[int, int]):
        gc.suggest_route(target)
        _refresh()

    def handle_pause():
        stop_simulation()
        gc.toggle_pause()
        _refresh()

    def handle_restart():
        stop_simulation()
        start_game = GameController(
            layout_id=layout_id.value,
            difficulty=difficulty.value,
            seed=42,
        )
        controller.set(start_game)
        ai_hint_visible.set(False)
        _refresh()

    def goto_menu():
        stop_simulation()
        screen.set("menu")

    # ── Data extraction ───────────────────────────────────────────────────
    player = model.player
    p_status = player.status_dict()
    cfg = gc.model.cfg
    event_log = gc.get_event_log()
    nearby_objs = gc.get_nearby_interactables()
    decisions = model.consequences.decision_summary()
    beacon_pos = model.layout.radio_beacon_pos

    # ── Victory / Defeat screens ──────────────────────────────────────────
    if state == "victory":
        stats = model.get_stats_snapshot()
        VictoryScreen(stats=stats, on_restart=handle_restart)
        return

    if state == "defeat" or not player.is_alive():
        if state != "defeat":
            model._defeat(player.death_cause())
        stats = model.get_stats_snapshot()
        DefeatScreen(reason=model.defeat_reason, stats=stats, on_restart=handle_restart)
        return

    # ── Main game layout ──────────────────────────────────────────────────
    solara.Style(GLOBAL_CSS)
    # Inject and execute keyboard listener on component mount
    solara.HTML(
        tag="div",
        style="display:none;",
        unsafe_innerHTML=KEYBOARD_INJECT_HTML,
    )

    # Header bar (exact original layout & buttons)
    with solara.Row(
        style=f"background:{COLORS['bg_secondary']}; border-bottom:1px solid {COLORS['border']}; padding:8px 16px; align-items:center; justify-content:space-between; position:sticky; top:0; z-index:100;"
    ):
        solara.HTML(
            tag="span",
            style=f"font-family:'Kode Mono',Rajdhani,sans-serif; font-size:20px; font-weight:700; letter-spacing:2px; color:{COLORS['accent_cyan']};",
            unsafe_innerHTML="🦋 BUTTERFLY EFFECT: ISLAND SURVIVAL",
        )
        with solara.Row(style="gap:8px; align-items:center;"):
            solara.Text(
                f"Turn {model.turn}",
                style=f"font-family:'Kode Mono','Courier New',monospace; font-size:13px; color:{COLORS['text_secondary']};",
            )
            if model.storm_active:
                solara.HTML(tag="span", style=f"color:{COLORS['accent_red']}; font-size:13px; font-weight:600;", unsafe_innerHTML="🌩️ STORM")

            if is_simulating.value:
                solara.HTML(tag="span", style=f"color:{COLORS['accent_cyan']}; font-weight:700; font-size:12px; font-family:'Kode Mono',sans-serif; text-shadow:0 0 10px rgba(34,211,238,0.7);", unsafe_innerHTML="🤖 SIMULATING (A*)")

            if is_simulating.value:
                solara.Button(
                    "⏹️ Stop Sim",
                    on_click=stop_simulation,
                    classes=["btn-action-simulate", "btn-action-stop-sim"],
                    style="background:linear-gradient(135deg,#ef4444,#dc2626); border:1px solid #f87171; border-radius:6px; color:#fff; padding:5px 12px; font-size:12px; font-weight:700; cursor:pointer; box-shadow:0 0 12px rgba(239,68,68,0.6);",
                )
            else:
                solara.Button(
                    "⚡ Simulate (A*)",
                    on_click=start_simulation,
                    classes=["btn-action-simulate", "btn-action-start-sim"],
                    style="background:linear-gradient(135deg,#7c3aed,#22d3ee); border:1px solid #38bdf8; border-radius:6px; color:#fff; padding:5px 12px; font-size:12px; font-weight:700; cursor:pointer; box-shadow:0 0 10px rgba(124,58,237,0.4);",
                )

            paused_label = "▶ Resume" if state == "paused" else "⏸ Pause"
            solara.Button(
                paused_label,
                on_click=handle_pause,
                classes=["btn-action-pause"],
                style=f"background:{COLORS['bg_card']}; border:1px solid {COLORS['border']}; border-radius:6px; color:{COLORS['text_primary']}; padding:5px 12px; font-size:12px; cursor:pointer;",
            )
            solara.Button(
                "🏠 Menu",
                on_click=goto_menu,
                style=f"background:{COLORS['bg_card']}; border:1px solid {COLORS['border']}; border-radius:6px; color:{COLORS['text_primary']}; padding:5px 12px; font-size:12px; cursor:pointer;",
            )
            solara.Button(
                "🔄 Restart",
                on_click=handle_restart,
                style=f"background:{COLORS['bg_card']}; border:1px solid #f8514955; border-radius:6px; color:{COLORS['accent_red']}; padding:5px 12px; font-size:12px; cursor:pointer;",
            )

    # Pause overlay message
    if state == "paused":
        solara.HTML(
            tag="div",
            style=f"text-align:center; padding:40px; font-family:'Kode Mono',Rajdhani,sans-serif; font-size:36px; font-weight:700; color:{COLORS['accent_amber']}; letter-spacing:4px;",
            unsafe_innerHTML="⏸ PAUSED — Press P or click Resume to continue",
        )

    # Objective banner
    with solara.Column(style="padding:6px 16px 0;"):
        ObjectiveBanner(
            objective=model.mission_objective_text(),
            storm_active=model.storm_active,
        )

    # AI Hint bubble
    if ai_hint_visible.value and hint_text.value:
        with solara.Row(style=f"padding:0 16px 4px; align-items:center; gap:8px;"):
            solara.HTML(
                tag="div",
                style=f"background:linear-gradient(135deg,rgba(124,58,237,0.25),rgba(34,211,238,0.2)); border:1px solid rgba(168,85,247,0.5); border-radius:8px; padding:8px 14px; font-size:13px; color:{COLORS['accent_cyan']}; flex:1;",
                unsafe_innerHTML=f"💡 AI Adviser: {hint_text.value}",
            )
            solara.Button(
                "✕",
                on_click=lambda: ai_hint_visible.set(False),
                style=f"background:transparent; border:none; color:{COLORS['text_secondary']}; font-size:16px; cursor:pointer; padding:4px;",
            )

    # Three-column layout (exact original column sizes & order)
    with solara.Row(
        style="padding:8px 12px; gap:10px; align-items:start;",
    ):
        # ── Left panel ────────────────────────────────────────────────────
        with solara.Column(style="width:210px; flex-shrink:0; gap:0px;"):
            StatsPanel(
                player_status=p_status,
                turns_remaining=model.turns_remaining,
                mission_turns=cfg.mission_turns,
            )
            InventoryPanel(
                inventory=p_status.get("inventory", {}),
                inv_used=p_status.get("inv_used", 0),
                inv_cap=p_status.get("inv_cap", 8),
                has_map=p_status.get("has_map", False),
                has_battery=p_status.get("has_battery", False),
            )
            # Position display
            with solara.Column(style=f"background:{COLORS['bg_panel']}; border:1px solid {COLORS['border']}; border-radius:8px; padding:8px 10px; margin-bottom:8px;"):
                solara.Text(
                    f"📍 Position: ({player.x}, {player.y})",
                    style=f"font-family:'Kode Mono','Courier New',monospace; font-size:12px; color:{COLORS['text_secondary']};",
                )
                solara.Text(
                    f"🗺️ Map: {'✅' if player.has_map else '❌'}  🔋 Battery: {'✅' if player.has_battery else '❌'}",
                    style=f"font-size:12px; color:{COLORS['text_secondary']};",
                )

        # ── Centre — grid ─────────────────────────────────────────────────
        with solara.Column(style="flex:1; align-items:center; gap:8px;"):
            IslandGrid(
                model=model,
                player_pos=(player.x, player.y),
                turn=model.turn,
                tick_val=tick.value,
                on_cell_click=handle_cell_click,
                cell_size=38,
            )

        # ── Right panel ───────────────────────────────────────────────────
        with solara.Column(style="width:220px; flex-shrink:0; gap:0px;"):
            DirectionPad(on_move=handle_move)

            InteractionPanel(
                nearby_objects=nearby_objs,
                on_interact=handle_interact,
                on_eat=handle_eat,
                on_drink=handle_drink,
                on_medicine=handle_medicine,
                on_wait=handle_wait,
                on_hint=handle_hint,
                on_path=handle_path,
                beacon_pos=beacon_pos,
                on_simulate_step=handle_simulate_step,
                on_simulate_toggle=toggle_simulation,
                on_simulate_start=start_simulation,
                on_simulate_stop=stop_simulation,
                is_simulating=is_simulating.value,
            )

            EventLog(log_entries=event_log)

            ButterflyPanel(decisions=decisions)


# ─────────────────────────────────────────────────────────────────────────────
# Root component — router
# ─────────────────────────────────────────────────────────────────────────────

@solara.component
def Page():
    solara.Style(GLOBAL_CSS)
    solara.HTML(
        tag="div",
        style="display:none;",
        unsafe_innerHTML=KEYBOARD_INJECT_HTML,
    )

    cur = screen.value
    if cur == "menu":
        MenuScreen()
    elif cur == "game":
        GameScreen()
    elif cur == "instructions":
        InstructionsScreen()
    else:
        MenuScreen()
