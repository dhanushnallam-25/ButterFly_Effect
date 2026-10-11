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
from ui.styles import GLOBAL_CSS, COLORS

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
tick          = solara.reactive(0)             # incremented to force re-render
key_input     = solara.reactive("")            # keyboard/click action channel


def _refresh():
    tick.set(tick.value + 1)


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
                var hb = document.querySelector('.btn-action-hint');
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
        gc = GameController(
            layout_id=layout_id.value,
            difficulty=difficulty.value,
            seed=42,
        )
        controller.set(gc)
        screen.set("game")

    def show_instructions():
        screen.set("instructions")

    with solara.Column(
        style=f"background:radial-gradient(ellipse at 50% 30%,#0d2a1e 0%,{COLORS['bg_primary']} 70%); min-height:100vh; align-items:center; justify-content:center; padding:40px;",
        gap="0px",
    ):
        # Title
        solara.HTML(
            tag="div",
            style="text-align:center; margin-bottom:8px;",
            unsafe_innerHTML=f"""<div style='font-family:Rajdhani,sans-serif; font-size:58px; font-weight:700; letter-spacing:5px;
                background:linear-gradient(135deg,#3fb950,#58a6ff,#d29922);
                -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text;'>
                🦋 BUTTERFLY EFFECT</div>
                <div style='font-family:Rajdhani,sans-serif; font-size:22px; letter-spacing:5px; color:{COLORS["text_secondary"]}; margin-top:-4px;'>
                ISLAND SURVIVAL</div>
                <div style='font-size:15px; color:{COLORS["text_secondary"]}; margin-top:12px; font-style:italic;'>
                Every Choice Changes Your Future.</div>""",
        )

        # Story card
        solara.HTML(
            tag="div",
            style=f"background:{COLORS['bg_panel']}; border:1px solid {COLORS['border']}; border-radius:12px; padding:20px 28px; max-width:560px; margin:24px 0; text-align:center; color:{COLORS['text_secondary']}; font-size:14px; line-height:1.7;",
            unsafe_innerHTML=(
                "Stranded on a mysterious island after a storm destroys your boat, "
                "you must explore, gather resources, and repair a rescue beacon before the final storm arrives. "
                "<br><br>"
                f"<strong style='color:{COLORS['accent_green']};'>Beware:</strong> decisions you make now will echo through time. "
                "Cut a tree, and expose yourself to danger. Help a stranger, and receive unexpected aid."
            ),
        )

        # Settings
        with solara.Column(style=f"background:{COLORS['bg_panel']}; border:1px solid {COLORS['border']}; border-radius:12px; padding:20px; max-width:420px; width:100%; margin-bottom:20px;"):
            solara.Text("GAME SETTINGS", style=f"font-weight:700; font-size:12px; letter-spacing:2px; color:{COLORS['accent_cyan']}; margin-bottom:16px; text-align:center;")

            solara.Text("Difficulty:", style=f"font-size:13px; color:{COLORS['text_secondary']}; margin-bottom:6px;")
            with solara.Row(style="gap:8px; margin-bottom:14px;"):
                for diff_name, diff_cfg in DIFFICULTIES.items():
                    selected = difficulty.value == diff_name
                    style = (
                        f"background:linear-gradient(135deg,#1f6feb,#388bfd); border:2px solid #388bfd; border-radius:8px; color:#fff; padding:8px 16px; font-size:13px; font-weight:600; cursor:pointer;"
                        if selected else
                        f"background:{COLORS['bg_card']}; border:1px solid {COLORS['border']}; border-radius:8px; color:{COLORS['text_secondary']}; padding:8px 16px; font-size:13px; cursor:pointer;"
                    )
                    solara.Button(diff_cfg.label, on_click=lambda d=diff_name: difficulty.set(d), style=style)

            solara.Text("Island:", style=f"font-size:13px; color:{COLORS['text_secondary']}; margin-bottom:6px;")
            with solara.Row(style="gap:8px; flex-wrap:wrap;"):
                for lid in get_all_layout_ids():
                    selected = layout_id.value == lid
                    lay = LAYOUTS[lid]
                    style = (
                        f"background:linear-gradient(135deg,#1a4731,#3fb950); border:2px solid #3fb950; border-radius:8px; color:#fff; padding:7px 12px; font-size:12px; font-weight:600; cursor:pointer;"
                        if selected else
                        f"background:{COLORS['bg_card']}; border:1px solid {COLORS['border']}; border-radius:8px; color:{COLORS['text_secondary']}; padding:7px 12px; font-size:12px; cursor:pointer;"
                    )
                    solara.Button(lay.name, on_click=lambda l=lid: layout_id.set(l), style=style)

        # CTA buttons
        with solara.Row(style="gap:14px; margin-top:8px; align-items:center;"):
            solara.Button(
                "🚀 Start Game (Press Enter)",
                on_click=start_game,
                classes=["btn-start-game"],
                style=f"background:linear-gradient(135deg,#1a4731,#3fb950); border:2px solid #58a6ff; box-shadow:0 0 20px #3fb95066; border-radius:10px; color:#fff; padding:16px 40px; font-size:20px; font-weight:700; cursor:pointer; letter-spacing:1px;",
            )
            solara.Button(
                "📖 Instructions",
                on_click=show_instructions,
                style=f"background:{COLORS['bg_card']}; border:1px solid {COLORS['border']}; border-radius:10px; color:{COLORS['text_primary']}; padding:16px 24px; font-size:16px; cursor:pointer;",
            )

        # Enter key shortcut on menu
        solara.HTML(
            tag="div",
            style="display:none;",
            unsafe_innerHTML="""<img src="data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7" style="display:none;" onload="(function(){
                window.addEventListener('keydown', function(e){
                    if (e.key === 'Enter' || e.code === 'Enter') {
                        const b = document.querySelector('.btn-start-game');
                        if (b) b.click();
                    }
                }, { once: true });
            })()" />""",
        )


# ─────────────────────────────────────────────────────────────────────────────
# Instructions screen
# ─────────────────────────────────────────────────────────────────────────────

@solara.component
def InstructionsScreen():
    with solara.Column(
        style=f"background:{COLORS['bg_primary']}; min-height:100vh; padding:40px; align-items:center;",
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
                    <tr><td style='padding:4px 12px; border:1px solid {COLORS["border"]};'>H</td><td style='padding:4px 12px; border:1px solid {COLORS["border"]};'>Request AI Hint</td></tr>
                    <tr><td style='padding:4px 12px; border:1px solid {COLORS["border"]};'>P / Space</td><td style='padding:4px 12px; border:1px solid {COLORS["border"]};'>Pause / Resume</td></tr>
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
# Main game screen
# ─────────────────────────────────────────────────────────────────────────────

@solara.component
def GameScreen():
    _ = tick.value  # Subscribes GameScreen to tick updates so _refresh() triggers an immediate re-render!
    gc: GameController = controller.value
    if gc is None:
        screen.set("menu")
        return

    model = gc.model
    state = model.state

    # ── Dispatch actions ──────────────────────────────────────────────────

    def handle_move(direction: str):
        gc.move(direction)
        _refresh()

    def handle_cell_click(x: int, y: int):
        px, py = model.player.x, model.player.y
        if abs(x - px) + abs(y - py) <= 1:
            gc.move_to_cell(x, y)
        else:
            gc.suggest_route((x, y))
        _refresh()

    def handle_interact(obj_id: str):
        gc.interact(obj_id)
        _refresh()

    def handle_eat():
        gc.eat()
        _refresh()

    def handle_drink():
        gc.drink()
        _refresh()

    def handle_medicine():
        gc.apply_medicine()
        _refresh()

    def handle_wait():
        gc.wait_turn()
        _refresh()

    def handle_hint():
        h = gc.get_ai_hint()
        hint_text.set(h)
        ai_hint_visible.set(True)
        _refresh()

    def handle_path(goal):
        gc.suggest_route(goal)
        _refresh()

    def handle_pause():
        gc.toggle_pause()
        _refresh()

    def handle_restart():
        gc.restart()
        hint_text.set("")
        ai_hint_visible.set(False)
        _refresh()

    def goto_menu():
        screen.set("menu")

    def handle_key_action(val: str):
        if not val:
            return
        parts = val.split(":")
        act = parts[0]
        if act == "up":
            handle_move("up")
        elif act == "down":
            handle_move("down")
        elif act == "left":
            handle_move("left")
        elif act == "right":
            handle_move("right")
        elif act == "interact":
            if nearby_objs:
                handle_interact(nearby_objs[0].obj_id)
        elif act == "hint":
            handle_hint()
        elif act == "pause":
            handle_pause()
        elif act == "eat":
            handle_eat()
        elif act == "drink":
            handle_drink()
        elif act == "medicine":
            handle_medicine()
        elif act == "wait":
            handle_wait()
        elif act == "cell":
            if len(parts) >= 2:
                coords = parts[1].split(",")
                handle_cell_click(int(coords[0]), int(coords[1]))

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

    if state == "defeat":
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

    # Header bar
    with solara.Row(
        style=f"background:{COLORS['bg_secondary']}; border-bottom:1px solid {COLORS['border']}; padding:8px 16px; align-items:center; justify-content:space-between; position:sticky; top:0; z-index:100;"
    ):
        solara.HTML(
            tag="span",
            style=f"font-family:Rajdhani,sans-serif; font-size:20px; font-weight:700; letter-spacing:2px; color:{COLORS['accent_green']};",
            unsafe_innerHTML="🦋 BUTTERFLY EFFECT: ISLAND SURVIVAL",
        )
        with solara.Row(style="gap:8px; align-items:center;"):
            solara.Text(
                f"Turn {model.turn}",
                style=f"font-family:'Courier New',monospace; font-size:13px; color:{COLORS['text_secondary']};",
            )
            if model.storm_active:
                solara.HTML(tag="span", style=f"color:{COLORS['accent_red']}; font-size:13px; font-weight:600;", unsafe_innerHTML="🌩️ STORM")

            paused_label = "▶ Resume" if state == "paused" else "⏸ Pause"
            solara.Button(
                paused_label,
                on_click=handle_pause,
                id="btn-pause",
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
            style=f"text-align:center; padding:40px; font-family:Rajdhani,sans-serif; font-size:36px; font-weight:700; color:{COLORS['accent_amber']}; letter-spacing:4px;",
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
                style=f"background:linear-gradient(135deg,#1a2860,#263880); border:1px solid #58a6ff55; border-radius:8px; padding:8px 14px; font-size:13px; color:{COLORS['accent_cyan']}; flex:1;",
                unsafe_innerHTML=f"💡 AI Adviser: {hint_text.value}",
            )
            solara.Button(
                "✕",
                on_click=lambda: ai_hint_visible.set(False),
                style=f"background:transparent; border:none; color:{COLORS['text_secondary']}; font-size:16px; cursor:pointer; padding:4px;",
            )

    # Three-column layout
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
                    style=f"font-family:'Courier New',monospace; font-size:12px; color:{COLORS['text_secondary']};",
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
                cell_size=34,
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
