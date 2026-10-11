"""
Main Solara application entry-point for Butterfly Effect: Island Survival.
Styled with Manipal Hackathon 2026 (M#26 - hackathon.manipal.edu) Aesthetic.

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
    VictoryScreen, DefeatScreen, MarqueeTicker, TopPillHeader
)
from ui.styles import GLOBAL_CSS, COLORS, get_butterfly_logo_data_uri

# ─────────────────────────────────────────────────────────────────────────────
# Global reactive state
# ─────────────────────────────────────────────────────────────────────────────

screen          = solara.reactive("menu")          # "menu" | "game" | "instructions"
difficulty      = solara.reactive("medium")
layout_id       = solara.reactive("jungle_shore")
controller      = solara.reactive(None)            # GameController instance
hint_text       = solara.reactive("")
ai_hint_visible = solara.reactive(False)
tick            = solara.reactive(0)               # incremented to force re-render
key_input       = solara.reactive("")              # keyboard action channel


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
# Menu screen — M#26 Hackathon Hero Page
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

    butterfly_logo = get_butterfly_logo_data_uri()

    with solara.Column(
        style="min-height:100vh; padding:0 0 50px; align-items:center;",
        gap="0px",
    ):
        # Top Pill Navigation Bar
        solara.HTML(
            tag="div",
            style="width:100%; max-width:1100px; padding:10px 16px 4px;",
            unsafe_innerHTML="""
            <div class="nav-pill-wrapper">
                <div style="display:flex; align-items:center; gap:8px;">
                    <span style="font-family:'Kode Mono',monospace; font-size:18px; font-weight:800; color:#fff;">🦋 M#26</span>
                    <span style="background:rgba(168,85,247,0.18); border:1px solid rgba(168,85,247,0.4); border-radius:9999px; padding:2px 8px; font-family:'Kode Mono',monospace; font-size:10px; font-weight:700; color:#c084fc; letter-spacing:1px;">
                        MANIPAL HACKATHON
                    </span>
                </div>
                <div style="display:flex; align-items:center; gap:16px; font-family:'Kode Mono',monospace; font-size:11px; color:#94a3b8; font-weight:600;">
                    <span style="color:#fff; border-bottom:1px solid #c084fc;">ORIGIN</span>
                    <span>CHAOS MATRIX</span>
                    <span>AI SIMULATION</span>
                </div>
                <div style="font-family:'Kode Mono',monospace; font-size:11px; font-weight:700; color:#22d3ee; background:rgba(34,211,238,0.1); border:1px solid rgba(34,211,238,0.3); border-radius:9999px; padding:4px 14px;">
                    FOUNDATIONS OF AI
                </div>
            </div>
            """,
        )

        # Marquee Ticker Banner
        MarqueeTicker(storm_active=False)

        # Hero Content Section
        with solara.Column(style="max-width:1050px; width:100%; padding:14px 24px; align-items:center;"):
            # Hero Titles
            solara.HTML(
                tag="div",
                style="text-align:center; margin-bottom:10px;",
                unsafe_innerHTML="""
                <div style="display:inline-block; border:1px solid rgba(168,85,247,0.4); background:rgba(168,85,247,0.12); border-radius:9999px; padding:4px 16px; margin-bottom:12px;">
                    <span style="font-family:'Kode Mono',monospace; font-size:11px; font-weight:700; text-transform:uppercase; letter-spacing:3px; color:#d8b4fe;">
                        MANIPAL HACKATHON 2026 • AI SIMULATION
                    </span>
                </div>
                <h1 style="font-family:'Kode Mono',monospace; font-size:68px; font-weight:900; letter-spacing:4px; line-height:1; color:#fff; margin-bottom:8px;">
                    M# <span style="background:linear-gradient(135deg,#c084fc 0%,#e879f9 50%,#818cf8 100%); -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text;">2026</span>
                </h1>
                <div style="font-family:'Kode Mono',monospace; font-size:24px; font-weight:800; letter-spacing:3px; color:#22d3ee; margin-bottom:12px;">
                    BUTTERFLY EFFECT: ISLAND SURVIVAL
                </div>
                <div style="font-family:'Kode Mono',monospace; font-size:14px; font-weight:700; letter-spacing:2px; color:#94a3b8; text-transform:uppercase;">
                    EVERYTHING STARTS <span style="color:#c084fc;">SMALL.</span>
                </div>
                """,
            )

            # Two column: Story narrative & 3D Butterfly image
            with solara.Row(style="width:100%; align-items:center; justify-content:center; gap:32px; margin:14px 0;"):
                # Left Narrative
                with solara.Column(style="flex:1; max-width:520px;"):
                    solara.HTML(
                        tag="div",
                        style="background:rgba(12,15,26,0.85); border:1px solid rgba(255,255,255,0.1); border-radius:14px; padding:22px 26px; backdrop-filter:blur(16px); font-size:14px; line-height:1.75; color:#cbd5e1; box-shadow:0 8px 32px rgba(0,0,0,0.5);",
                        unsafe_innerHTML="""
                        <p style="margin-bottom:12px;">
                            <strong style="color:#fff;">The Butterfly Effect isn't just chaos theory</strong> — it's how digital innovation works. A single line of code written in an obscure dorm room can cascade into a global paradigm shift.
                        </p>
                        <p style="margin-bottom:12px;">
                            Stranded on an uncharted island following a catastrophic shipwreck, explore the fog of war, collect vital resources, manage hunger & thirst, and repair the rescue beacon before the final storm arrives.
                        </p>
                        <p style="font-size:13px; color:#c084fc; font-family:'Kode Mono',monospace; font-weight:600;">
                            ⚡ Every decision triggers delayed consequences in the simulation matrix. You provide the flutter that starts the storm.
                        </p>
                        """,
                    )

                # Right: Official 3D butterfly image
                if butterfly_logo:
                    with solara.Column(style="align-items:center; justify-content:center;"):
                        solara.HTML(
                            tag="div",
                            style="display:flex; align-items:center; justify-content:center; position:relative;",
                            unsafe_innerHTML=f"""
                            <div style="position:absolute; width:260px; height:260px; border-radius:50%; background:radial-gradient(circle,rgba(168,85,247,0.35) 0%,transparent 70%); filter:blur(40px);"></div>
                            <img src="{butterfly_logo}" style="width:280px; max-width:100%; height:auto; position:relative; z-index:1; filter:drop-shadow(0 0 35px rgba(168,85,247,0.65));" alt="M#26 Butterfly" />
                            """,
                        )

            # Live Stats of Chaos Row (Exact layout from hackathon.manipal.edu)
            solara.HTML(
                tag="div",
                style="width:100%; margin:16px 0;",
                unsafe_innerHTML="""
                <div style="display:flex; align-items:center; gap:12px; margin-bottom:12px;">
                    <span style="font-family:'Kode Mono',monospace; font-size:11px; font-weight:700; letter-spacing:2px; text-transform:uppercase; color:#fff;">THE METRICS OF CHAOS</span>
                    <div style="flex:1; height:1px; background:rgba(255,255,255,0.1);"></div>
                </div>
                <div style="display:grid; grid-template-columns:repeat(4,1fr); gap:12px;">
                    <div class="cyber-card" style="text-align:center; padding:16px 10px;">
                        <div class="corner-tl"></div><div class="corner-tr"></div><div class="corner-bl"></div><div class="corner-br"></div>
                        <div style="font-family:'Kode Mono',monospace; font-size:32px; font-weight:800; color:#fff; text-shadow:0 0 15px rgba(34,211,238,0.6);">20×20</div>
                        <div style="font-family:'Kode Mono',monospace; font-size:10px; font-weight:700; color:#94a3b8; letter-spacing:1px; text-transform:uppercase; margin-top:4px;">ISLAND GRID</div>
                    </div>
                    <div class="cyber-card" style="text-align:center; padding:16px 10px;">
                        <div class="corner-tl"></div><div class="corner-tr"></div><div class="corner-bl"></div><div class="corner-br"></div>
                        <div style="font-family:'Kode Mono',monospace; font-size:32px; font-weight:800; color:#22d3ee; text-shadow:0 0 15px rgba(34,211,238,0.6);">A*</div>
                        <div style="font-family:'Kode Mono',monospace; font-size:10px; font-weight:700; color:#94a3b8; letter-spacing:1px; text-transform:uppercase; margin-top:4px;">PATHFINDING MATRIX</div>
                    </div>
                    <div class="cyber-card" style="text-align:center; padding:16px 10px;">
                        <div class="corner-tl"></div><div class="corner-tr"></div><div class="corner-bl"></div><div class="corner-br"></div>
                        <div style="font-family:'Kode Mono',monospace; font-size:32px; font-weight:800; color:#c084fc; text-shadow:0 0 15px rgba(168,85,247,0.6);">5+</div>
                        <div style="font-family:'Kode Mono',monospace; font-size:10px; font-weight:700; color:#94a3b8; letter-spacing:1px; text-transform:uppercase; margin-top:4px;">CHAOS CHAINS</div>
                    </div>
                    <div class="cyber-card" style="text-align:center; padding:16px 10px;">
                        <div class="corner-tl"></div><div class="corner-tr"></div><div class="corner-bl"></div><div class="corner-br"></div>
                        <div style="font-family:'Kode Mono',monospace; font-size:32px; font-weight:800; color:#10b981; text-shadow:0 0 15px rgba(16,185,129,0.6);">77/77</div>
                        <div style="font-family:'Kode Mono',monospace; font-size:10px; font-weight:700; color:#94a3b8; letter-spacing:1px; text-transform:uppercase; margin-top:4px;">AI TESTS PASSED</div>
                    </div>
                </div>
                """,
            )

            # Simulation Configuration Card
            with solara.Div(style="position:relative; width:100%; margin:16px 0;"):
                solara.HTML(tag="div", style="position:relative; width:100%; height:0;", unsafe_innerHTML="""
                    <div class="corner-purple-tl"></div><div class="corner-purple-tr"></div>
                    <div class="corner-purple-bl"></div><div class="corner-purple-br"></div>
                """)
                with solara.Column(style="background:rgba(12,15,26,0.9); border:1px solid rgba(168,85,247,0.3); border-radius:14px; padding:20px 24px; backdrop-filter:blur(16px);"):
                    solara.HTML(
                        tag="div",
                        style="font-family:'Kode Mono',monospace; font-size:12px; font-weight:700; letter-spacing:2px; color:#c084fc; text-transform:uppercase; margin-bottom:14px; display:flex; align-items:center; gap:8px;",
                        unsafe_innerHTML="""<span style="display:inline-block; width:6px; height:6px; border-radius:50%; background:#a855f7; box-shadow:0 0 8px #a855f7;"></span> SIMULATION PARAMETERS""",
                    )

                    # Difficulty
                    solara.Text("Select Difficulty:", style="font-family:'Kode Mono',monospace; font-size:11px; font-weight:600; color:#94a3b8; margin-bottom:6px;")
                    with solara.Row(style="gap:8px; margin-bottom:16px;"):
                        for diff_name, diff_cfg in DIFFICULTIES.items():
                            selected = difficulty.value == diff_name
                            btn_style = (
                                "background:linear-gradient(135deg,#7c3aed,#4f46e5); border:1px solid rgba(255,255,255,0.3); border-radius:9999px; color:#fff; padding:7px 18px; font-family:'Kode Mono',monospace; font-size:12px; font-weight:700; cursor:pointer; box-shadow:0 0 16px rgba(124,58,237,0.5);"
                                if selected else
                                "background:rgba(255,255,255,0.05); border:1px solid rgba(255,255,255,0.12); border-radius:9999px; color:#94a3b8; padding:7px 18px; font-family:'Kode Mono',monospace; font-size:12px; font-weight:600; cursor:pointer;"
                            )
                            solara.Button(diff_cfg.label, on_click=lambda d=diff_name: difficulty.set(d), style=btn_style)

                    # Island Layout
                    solara.Text("Select Island Terrain:", style="font-family:'Kode Mono',monospace; font-size:11px; font-weight:600; color:#94a3b8; margin-bottom:6px;")
                    with solara.Row(style="gap:8px; flex-wrap:wrap;"):
                        for lid in get_all_layout_ids():
                            selected = layout_id.value == lid
                            lay = LAYOUTS[lid]
                            btn_style = (
                                "background:linear-gradient(135deg,rgba(34,211,238,0.2),rgba(14,165,233,0.3)); border:1px solid rgba(34,211,238,0.6); border-radius:8px; color:#fff; padding:8px 14px; font-family:'Kode Mono',monospace; font-size:12px; font-weight:700; cursor:pointer; box-shadow:0 0 14px rgba(34,211,238,0.25);"
                                if selected else
                                "background:rgba(255,255,255,0.05); border:1px solid rgba(255,255,255,0.12); border-radius:8px; color:#94a3b8; padding:8px 14px; font-family:'Kode Mono',monospace; font-size:12px; font-weight:600; cursor:pointer;"
                            )
                            solara.Button(lay.name, on_click=lambda l=lid: layout_id.set(l), style=btn_style)

            # CTA Buttons
            with solara.Row(style="gap:16px; margin-top:10px; align-items:center; justify-content:center;"):
                solara.Button(
                    "🚀 ENTER SIMULATION (Press Enter)",
                    on_click=start_game,
                    classes=["btn-start-game"],
                    style="background:linear-gradient(135deg,#7c3aed 0%,#a855f7 50%,#4f46e5 100%); border:1px solid rgba(255,255,255,0.3); border-radius:9999px; color:#ffffff; font-family:'Kode Mono',monospace; font-size:15px; font-weight:800; letter-spacing:1px; padding:15px 40px; cursor:pointer; box-shadow:0 0 30px rgba(168,85,247,0.55);",
                )
                solara.Button(
                    "📖 RULEBOOK & CONTROLS",
                    on_click=show_instructions,
                    style="background:rgba(255,255,255,0.06); border:1px solid rgba(255,255,255,0.18); border-radius:9999px; color:#ffffff; font-family:'Kode Mono',monospace; font-size:13px; font-weight:700; padding:15px 28px; cursor:pointer;",
                )


# ─────────────────────────────────────────────────────────────────────────────
# Instructions screen — Cyber Rulebook Dossier
# ─────────────────────────────────────────────────────────────────────────────

@solara.component
def InstructionsScreen():
    with solara.Column(
        style=f"background:{COLORS['bg_primary']}; min-height:100vh; padding:20px 16px 40px; align-items:center;",
    ):
        # Top Header
        solara.HTML(
            tag="div",
            style="width:100%; max-width:850px; margin-bottom:12px;",
            unsafe_innerHTML="""
            <div class="nav-pill-wrapper" style="margin:0 0 12px;">
                <div style="font-family:'Kode Mono',monospace; font-size:16px; font-weight:800; color:#fff;">🦋 M#26 DOSSIER</div>
                <div style="font-family:'Kode Mono',monospace; font-size:11px; font-weight:700; color:#c084fc;">EMBRACE THE CHAOS</div>
            </div>
            """,
        )

        with solara.Div(style="position:relative; max-width:850px; width:100%;"):
            solara.HTML(tag="div", style="position:relative; width:100%; height:0;", unsafe_innerHTML="""
                <div class="corner-tl" style="width:12px; height:12px;"></div><div class="corner-tr" style="width:12px; height:12px;"></div>
                <div class="corner-bl" style="width:12px; height:12px;"></div><div class="corner-br" style="width:12px; height:12px;"></div>
            """)
            with solara.Column(
                style="background:rgba(12,15,26,0.92); border:1px solid rgba(34,211,238,0.25); border-radius:16px; padding:28px 32px; backdrop-filter:blur(20px);"
            ):
                solara.HTML(
                    tag="div",
                    unsafe_innerHTML=f"""
                    <h2 style="font-family:'Kode Mono',monospace; font-size:32px; font-weight:800; letter-spacing:2px; color:#fff; margin-bottom:16px;">
                        EMBRACE THE <span style="color:{COLORS['accent_purple']};">CHAOS</span>
                    </h2>

                    <h3 style="font-family:'Kode Mono',monospace; font-size:14px; font-weight:700; color:{COLORS['accent_cyan']}; margin:16px 0 6px; text-transform:uppercase;">
                        🎯 Prime Directive
                    </h3>
                    <p style="color:#94a3b8; font-size:13px; line-height:1.7; margin-bottom:12px;">
                        Locate the radio beacon, gather a battery from the island caves, harvest 2 wood supplies to repair the chassis, and broadcast the rescue frequency before the final storm makes landfall.
                    </p>

                    <h3 style="font-family:'Kode Mono',monospace; font-size:14px; font-weight:700; color:{COLORS['accent_cyan']}; margin:16px 0 6px; text-transform:uppercase;">
                        ⌨️ Hardware Controls
                    </h3>
                    <table style="width:100%; color:#cbd5e1; font-family:'Kode Mono',monospace; font-size:12px; border-collapse:collapse; margin-bottom:16px;">
                        <tr style="border-bottom:1px solid rgba(255,255,255,0.08);"><td style="padding:6px 0; color:#fff; font-weight:700;">W / A / S / D</td><td style="color:#94a3b8;">Navigate Up / Left / Down / Right</td></tr>
                        <tr style="border-bottom:1px solid rgba(255,255,255,0.08);"><td style="padding:6px 0; color:#fff; font-weight:700;">Arrow Keys (↑ ← ↓ →)</td><td style="color:#94a3b8;">Alternative movement keys</td></tr>
                        <tr style="border-bottom:1px solid rgba(255,255,255,0.08);"><td style="padding:6px 0; color:#fff; font-weight:700;">E</td><td style="color:#94a3b8;">Interact with adjacent point of interest</td></tr>
                        <tr style="border-bottom:1px solid rgba(255,255,255,0.08);"><td style="padding:6px 0; color:#fff; font-weight:700;">H</td><td style="color:#94a3b8;">Consult Utility Decision Engine (AI Hint)</td></tr>
                        <tr style="border-bottom:1px solid rgba(255,255,255,0.08);"><td style="padding:6px 0; color:#fff; font-weight:700;">1, 2, 3</td><td style="color:#94a3b8;">Consume Eat (1), Drink (2), Medicine (3)</td></tr>
                        <tr style="border-bottom:1px solid rgba(255,255,255,0.08);"><td style="padding:6px 0; color:#fff; font-weight:700;">Space</td><td style="color:#94a3b8;">Wait turn / Rest</td></tr>
                        <tr style="border-bottom:1px solid rgba(255,255,255,0.08);"><td style="padding:6px 0; color:#fff; font-weight:700;">P</td><td style="color:#94a3b8;">Pause / Resume simulation session</td></tr>
                    </table>

                    <h3 style="font-family:'Kode Mono',monospace; font-size:14px; font-weight:700; color:{COLORS['accent_purple']}; margin:16px 0 6px; text-transform:uppercase;">
                        🦋 Multi-Stage Consequence Architecture
                    </h3>
                    <p style="color:#94a3b8; font-size:13px; line-height:1.7;">
                        In accordance with chaos theory, every action causes cascading ripples. Logging trees provides lumber immediately but damages ground cover when storms hit. Offering pharmaceuticals to injured survivors yields valuable reconnaissance later.
                    </p>
                    """,
                )

                solara.Button(
                    "← Return to Command Menu",
                    on_click=lambda: screen.set("menu"),
                    style="margin-top:20px; background:rgba(255,255,255,0.06); border:1px solid rgba(255,255,255,0.18); border-radius:9999px; color:#ffffff; font-family:'Kode Mono',monospace; font-size:13px; font-weight:700; padding:10px 24px; cursor:pointer;",
                )


# ─────────────────────────────────────────────────────────────────────────────
# Main game screen — M#26 Cyber Simulation HUD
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
        gc.wait()
        _refresh()

    def handle_hint():
        h = gc.get_hint()
        hint_text.set(h)
        ai_hint_visible.set(True)

    def handle_path(target: Tuple[int, int]):
        gc.suggest_route(target)
        _refresh()

    def handle_pause():
        gc.toggle_pause()
        _refresh()

    def handle_restart():
        start_game = GameController(
            layout_id=layout_id.value,
            difficulty=difficulty.value,
            seed=42,
        )
        controller.set(start_game)
        ai_hint_visible.set(False)
        _refresh()

    def goto_menu():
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

    # Floating Pill Header
    TopPillHeader(
        turn=model.turn,
        storm_active=model.storm_active,
        is_paused=(state == "paused"),
        on_pause=handle_pause,
        on_menu=goto_menu,
    )

    # Marquee Ticker
    MarqueeTicker(storm_active=model.storm_active)

    # Pause overlay banner
    if state == "paused":
        solara.HTML(
            tag="div",
            style="text-align:center; padding:16px; margin:0 14px 8px; background:rgba(245,158,11,0.15); border:1px solid #f59e0b; border-radius:10px; font-family:'Kode Mono',monospace; font-size:16px; font-weight:700; color:#fbbf24; letter-spacing:2px;",
            unsafe_innerHTML="⏸ SIMULATION PAUSED — Press P or click Resume to continue",
        )

    # Objective banner
    ObjectiveBanner(
        objective=model.mission_objective_text(),
        storm_active=model.storm_active,
    )

    # AI Hint notification
    if ai_hint_visible.value and hint_text.value:
        with solara.Row(style="padding:0 14px 6px; align-items:center; gap:8px;"):
            solara.HTML(
                tag="div",
                style="background:linear-gradient(135deg,rgba(124,58,237,0.25),rgba(34,211,238,0.2)); border:1px solid rgba(168,85,247,0.5); border-radius:10px; padding:8px 14px; font-family:'Kode Mono',monospace; font-size:12px; font-weight:600; color:#e0e7ff; flex:1; box-shadow:0 0 20px rgba(168,85,247,0.2);",
                unsafe_innerHTML=f"💡 AI ADVISER: {hint_text.value}",
            )
            solara.Button(
                "✕",
                on_click=lambda: ai_hint_visible.set(False),
                style="background:transparent; border:none; color:#94a3b8; font-size:16px; cursor:pointer; padding:4px;",
            )

    # Three-column layout
    with solara.Row(
        style="padding:4px 12px; gap:10px; align-items:start;",
    ):
        # ── Left panel ────────────────────────────────────────────────────
        with solara.Column(style="width:215px; flex-shrink:0; gap:0px;"):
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
            with solara.Div(style="position:relative; margin-bottom:8px;"):
                solara.HTML(tag="div", style="position:relative; width:100%; height:0;", unsafe_innerHTML="""
                    <div class="corner-tl"></div><div class="corner-tr"></div>
                    <div class="corner-bl"></div><div class="corner-br"></div>
                """)
                with solara.Column(style=f"background:{COLORS['bg_panel']}; border:1px solid rgba(255,255,255,0.1); border-radius:12px; padding:10px 12px; backdrop-filter:blur(16px);"):
                    solara.HTML(
                        tag="div",
                        style="font-family:'Kode Mono',monospace; font-size:11px; font-weight:700; color:#22d3ee; margin-bottom:4px;",
                        unsafe_innerHTML=f"📍 COORDS: ({player.x:02d}, {player.y:02d})",
                    )
                    solara.HTML(
                        tag="div",
                        style="font-family:'Kode Mono',monospace; font-size:11px; color:#94a3b8;",
                        unsafe_innerHTML=f"🗺️ MAP: {'✅' if player.has_map else '❌'} &nbsp; 🔋 BAT: {'✅' if player.has_battery else '❌'}",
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
        with solara.Column(style="width:225px; flex-shrink:0; gap:0px;"):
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

            ButterflyPanel(decisions=decisions)

            EventLog(log_entries=event_log)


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
