"""
Solara UI Components for Butterfly Effect: Island Survival.
Styled with Manipal Hackathon 2026 (M#26 - hackathon.manipal.edu) Cyberpunk Aesthetic.
"""
from __future__ import annotations
import solara
from typing import Any, Dict, List, Optional, Tuple, Callable

from model.world_entities import (
    ObjType, Terrain, OBJECT_SYMBOL, TERRAIN_SYMBOL,
    WALKABLE_TERRAIN
)
from ui.styles import TERRAIN_BG, OBJECT_GLOW, COLORS, get_butterfly_logo_data_uri


# ─────────────────────────────────────────────────────────────────────────────
# Manipal Hackathon 2026 Marquee Ticker
# ─────────────────────────────────────────────────────────────────────────────

@solara.component
def MarqueeTicker(storm_active: bool = False):
    alert_badge = "🌩️ STORM APPROACHING HAZARD ZONES" if storm_active else "SIMULATION ACTIVE"
    text = (
        f"🦋 M#26 • THE BUTTERFLY EFFECT • A SINGLE CHOICE CASCADES • "
        f"MANIPAL HACKATHON 2026 AI SIMULATION • EMBRACE THE CHAOS • "
        f"{alert_badge} • REPAIR THE BEACON BEFORE THE FINAL STORM • "
        f"A* PATHFINDING MATRIX READY • UTILITY DECISION ENGINE ONLINE • "
    )
    # Duplicate for continuous seamless scroll
    full_text = text + text

    solara.HTML(
        tag="div",
        style="width:100%; overflow:hidden; white-space:nowrap; border-top:1px solid rgba(217,70,239,0.3); border-bottom:1px solid rgba(217,70,239,0.3); background:linear-gradient(90deg,#18052b 0%,#2a0847 50%,#18052b 100%); padding:6px 0; margin-bottom:8px;",
        unsafe_innerHTML=f"""
        <div style="display:inline-flex; align-items:center; animation:marquee-scroll 35s linear infinite; font-family:'Kode Mono',monospace; font-size:12px; font-weight:600; letter-spacing:1.5px; text-transform:uppercase; color:#f5d0fe;">
            <span>{full_text}</span>
        </div>
        """,
    )


# ─────────────────────────────────────────────────────────────────────────────
# Floating Pill Navigation Bar (M#26 Header)
# ─────────────────────────────────────────────────────────────────────────────

@solara.component
def TopPillHeader(
    turn: int,
    storm_active: bool,
    is_paused: bool,
    on_pause: Callable,
    on_menu: Optional[Callable] = None,
):
    status_color = COLORS["accent_red"] if storm_active else COLORS["accent_green"]
    status_text  = "🌩️ STORM ACTIVE" if storm_active else "🟢 NORMAL WEATHER"
    pause_label  = "▶ RESUME" if is_paused else "⏸ PAUSE"

    with solara.Row(
        style="display:flex; align-items:center; justify-content:space-between; padding:8px 18px; margin:8px 12px 6px; border-radius:9999px; background:rgba(6,7,12,0.85); backdrop-filter:blur(20px); border:1px solid rgba(255,255,255,0.12); box-shadow:0 8px 32px rgba(0,0,0,0.5); z-index:40;"
    ):
        # Left brand
        with solara.Row(style="align-items:center; gap:10px; cursor:pointer;", on_click=on_menu):
            solara.HTML(
                tag="div",
                style="display:flex; align-items:center; gap:8px;",
                unsafe_innerHTML=f"""
                <span style="font-family:'Kode Mono',monospace; font-size:18px; font-weight:800; color:#fff; display:flex; align-items:center; gap:6px;">
                    🦋 M#26
                </span>
                <span style="background:rgba(168,85,247,0.18); border:1px solid rgba(168,85,247,0.4); border-radius:9999px; padding:2px 8px; font-family:'Kode Mono',monospace; font-size:10px; font-weight:700; color:{COLORS['accent_purple']}; letter-spacing:1px;">
                    AI SIMULATION
                </span>
                """,
            )

        # Center nav items
        with solara.Row(style="align-items:center; gap:6px; display:flex;"):
            solara.HTML(
                tag="div",
                style="display:flex; align-items:center; gap:8px;",
                unsafe_innerHTML=f"""
                <div style="background:rgba(255,255,255,0.08); border:1px solid rgba(255,255,255,0.1); border-radius:9999px; padding:4px 14px; font-family:'Kode Mono',monospace; font-size:12px; font-weight:700; color:#fff; display:flex; align-items:center; gap:6px;">
                    <span style="display:inline-block; width:6px; height:6px; border-radius:50%; background:{COLORS['accent_cyan']}; box-shadow:0 0 8px {COLORS['accent_cyan']};"></span>
                    TURN {turn:02d}
                </div>
                <div style="background:{status_color}18; border:1px solid {status_color}44; border-radius:9999px; padding:4px 12px; font-family:'Kode Mono',monospace; font-size:11px; font-weight:700; color:{status_color};">
                    {status_text}
                </div>
                """,
            )

        # Right actions
        with solara.Row(style="align-items:center; gap:8px;"):
            solara.Button(
                pause_label,
                on_click=on_pause,
                id="btn-pause",
                classes=["btn-action-pause"],
                style=f"background:rgba(255,255,255,0.06); border:1px solid rgba(255,255,255,0.15); border-radius:9999px; color:#fff; font-family:'Kode Mono',monospace; font-size:11px; font-weight:700; padding:5px 14px; cursor:pointer;",
            )
            if on_menu:
                solara.Button(
                    "🏠 MENU",
                    on_click=on_menu,
                    style=f"background:linear-gradient(135deg,#7c3aed,#4f46e5); border:1px solid rgba(255,255,255,0.2); border-radius:9999px; color:#fff; font-family:'Kode Mono',monospace; font-size:11px; font-weight:700; padding:5px 14px; cursor:pointer; box-shadow:0 0 15px rgba(124,58,237,0.4);",
                )


# ─────────────────────────────────────────────────────────────────────────────
# Cyber Stat bar component
# ─────────────────────────────────────────────────────────────────────────────

@solara.component
def StatBar(label: str, value: int, max_val: int, color: str = "#10b981", emoji: str = ""):
    pct = max(0, min(100, int(value / max(max_val, 1) * 100)))
    if pct < 25:
        bar_color = COLORS["accent_red"]
    elif pct < 50:
        bar_color = COLORS["accent_amber"]
    else:
        bar_color = color

    with solara.Row(style="align-items:center; gap:6px; margin-bottom:6px;"):
        solara.Text(f"{emoji} {label}", style=f"font-size:11px; font-weight:600; color:{COLORS['text_secondary']}; width:62px; flex-shrink:0;")
        with solara.Column(style="flex:1;"):
            solara.HTML(
                tag="div",
                style=f"height:7px; background:rgba(0,0,0,0.5); border-radius:9999px; overflow:hidden; border:1px solid rgba(255,255,255,0.08);",
                unsafe_innerHTML=f"<div style='height:100%; width:{pct}%; background:linear-gradient(90deg,{bar_color}cc,{bar_color}); border-radius:9999px; transition:width 0.3s; box-shadow:0 0 8px {bar_color}66;'></div>",
            )
        solara.Text(f"{value}", style=f"font-family:'Kode Mono',monospace; font-size:11px; font-weight:700; width:30px; text-align:right; color:#ffffff;")


# ─────────────────────────────────────────────────────────────────────────────
# Cyber Player Stats Panel (M#26 Card with Reticles)
# ─────────────────────────────────────────────────────────────────────────────

@solara.component
def StatsPanel(player_status: Dict[str, Any], turns_remaining: int, mission_turns: int):
    hp     = player_status.get("health", 0)
    energy = player_status.get("energy", 0)
    hunger = player_status.get("hunger", 0)
    thirst = player_status.get("thirst", 0)

    timer_color = COLORS["accent_red"] if turns_remaining < 20 else (COLORS["accent_amber"] if turns_remaining < 40 else COLORS["accent_cyan"])

    with solara.Div(style="position:relative; margin-bottom:8px;"):
        solara.HTML(tag="div", style="position:relative; width:100%; height:0;", unsafe_innerHTML="""
            <div class="corner-tl"></div><div class="corner-tr"></div>
            <div class="corner-bl"></div><div class="corner-br"></div>
        """)
        with solara.Column(
            style=f"background:{COLORS['bg_panel']}; border:1px solid rgba(34,211,238,0.25); border-radius:12px; padding:12px 14px; backdrop-filter:blur(16px);"
        ):
            solara.HTML(
                tag="div",
                style=f"font-family:'Kode Mono',monospace; font-weight:700; font-size:11px; letter-spacing:1.5px; color:{COLORS['accent_cyan']}; margin-bottom:8px; display:flex; align-items:center; gap:6px;",
                unsafe_innerHTML="""<span style="display:inline-block; width:6px; height:6px; border-radius:50%; background:#22d3ee; box-shadow:0 0 6px #22d3ee;"></span> SURVIVAL HUD""",
            )
            StatBar("Health",  hp,          100, COLORS["health_green"], "❤️")
            StatBar("Energy",  energy,      100, COLORS["energy_blue"],  "⚡")
            StatBar("Hunger",  10 - hunger, 10,  COLORS["hunger_amber"], "🍖")
            StatBar("Thirst",  10 - thirst, 10,  COLORS["thirst_cyan"],  "💧")

            solara.HTML(tag="hr", style="border:0; border-top:1px solid rgba(255,255,255,0.08); margin:8px 0 6px;")

            solara.HTML(
                tag="div",
                style="text-align:center;",
                unsafe_innerHTML=f"""
                <div style="font-family:'Kode Mono',monospace; font-size:22px; font-weight:800; color:{timer_color}; text-shadow:0 0 12px {timer_color}66;">
                    ⏱️ {turns_remaining:02d} <span style="font-size:12px; font-weight:600; text-transform:uppercase; color:#94a3b8;">turns left</span>
                </div>
                """,
            )


# ─────────────────────────────────────────────────────────────────────────────
# Cyber Inventory panel
# ─────────────────────────────────────────────────────────────────────────────

@solara.component
def InventoryPanel(inventory: Dict[str, int], inv_used: int, inv_cap: int, has_map: bool, has_battery: bool):
    ITEM_EMOJI = {
        "wood":         "🪵",
        "medicine":     "💊",
        "battery":      "🔋",
        "map":          "🗺️",
        "food":         "🍖",
        "water_bottle": "💧",
    }
    with solara.Div(style="position:relative; margin-bottom:8px;"):
        solara.HTML(tag="div", style="position:relative; width:100%; height:0;", unsafe_innerHTML="""
            <div class="corner-tl"></div><div class="corner-tr"></div>
            <div class="corner-bl"></div><div class="corner-br"></div>
        """)
        with solara.Column(
            style=f"background:{COLORS['bg_panel']}; border:1px solid rgba(255,255,255,0.1); border-radius:12px; padding:12px 14px; backdrop-filter:blur(16px);"
        ):
            solara.HTML(
                tag="div",
                style=f"font-family:'Kode Mono',monospace; font-weight:700; font-size:11px; letter-spacing:1.5px; color:{COLORS['accent_cyan']}; margin-bottom:8px; display:flex; align-items:center; justify-content:space-between;",
                unsafe_innerHTML=f"""
                <div style="display:flex; align-items:center; gap:6px;">
                    <span style="display:inline-block; width:6px; height:6px; border-radius:50%; background:#22d3ee; box-shadow:0 0 6px #22d3ee;"></span>
                    INVENTORY
                </div>
                <span style="color:#94a3b8; font-size:11px;">{inv_used}/{inv_cap}</span>
                """,
            )
            if not inventory and not has_map and not has_battery:
                solara.Text("Bag empty — explore to find supplies", style=f"color:{COLORS['text_muted']}; font-size:11px; font-style:italic;")
            else:
                with solara.Row(style="flex-wrap:wrap; gap:4px;"):
                    for item_key, count in inventory.items():
                        emoji = ITEM_EMOJI.get(item_key, "📦")
                        solara.HTML(
                            tag="span",
                            style=f"display:inline-flex; align-items:center; gap:4px; background:rgba(255,255,255,0.06); border:1px solid rgba(255,255,255,0.15); border-radius:8px; padding:3px 8px; font-family:'Kode Mono',monospace; font-size:11px; color:#ffffff;",
                            unsafe_innerHTML=f"{emoji} {item_key.replace('_',' ')} <strong style='color:{COLORS['accent_cyan']};'>×{count}</strong>",
                        )


# ─────────────────────────────────────────────────────────────────────────────
# Cyber Objective banner
# ─────────────────────────────────────────────────────────────────────────────

@solara.component
def ObjectiveBanner(objective: str, storm_active: bool = False):
    with solara.Column(style="gap:4px; margin-bottom:8px; padding:0 4px;"):
        solara.HTML(
            tag="div",
            style=f"background:linear-gradient(135deg,rgba(16,185,129,0.15),rgba(6,78,59,0.3)); border:1px solid rgba(16,185,129,0.4); border-radius:10px; padding:8px 14px; font-family:'Kode Mono',monospace; font-weight:700; font-size:13px; color:#6ee7b7; display:flex; align-items:center; gap:8px; box-shadow:0 0 20px rgba(16,185,129,0.15);",
            unsafe_innerHTML=f"<span style='font-size:16px;'>🎯</span> {objective}",
        )
        if storm_active:
            solara.HTML(
                tag="div",
                style=f"background:linear-gradient(135deg,rgba(239,68,68,0.2),rgba(153,27,27,0.35)); border:1px solid {COLORS['accent_red']}; border-radius:10px; padding:6px 14px; color:#fca5a5; font-family:'Kode Mono',monospace; font-weight:700; font-size:11px; text-align:center; box-shadow:0 0 20px rgba(239,68,68,0.3);",
                unsafe_innerHTML="🌩️ CRITICAL: STORM ACTIVE — Clearings and Hazard Zones inflict heavy damage!",
            )


# ─────────────────────────────────────────────────────────────────────────────
# Cyber Event log
# ─────────────────────────────────────────────────────────────────────────────

@solara.component
def EventLog(log_entries: List[str]):
    with solara.Div(style="position:relative; margin-bottom:8px;"):
        solara.HTML(tag="div", style="position:relative; width:100%; height:0;", unsafe_innerHTML="""
            <div class="corner-purple-tl"></div><div class="corner-purple-tr"></div>
            <div class="corner-purple-bl"></div><div class="corner-purple-br"></div>
        """)
        with solara.Column(
            style=f"background:{COLORS['bg_panel']}; border:1px solid rgba(168,85,247,0.25); border-radius:12px; padding:10px 12px; backdrop-filter:blur(16px);"
        ):
            solara.HTML(
                tag="div",
                style=f"font-family:'Kode Mono',monospace; font-weight:700; font-size:11px; letter-spacing:1.5px; color:{COLORS['accent_purple']}; margin-bottom:6px; display:flex; align-items:center; gap:6px;",
                unsafe_innerHTML="""<span style="display:inline-block; width:6px; height:6px; border-radius:50%; background:#a855f7; box-shadow:0 0 6px #a855f7;"></span> SIMULATION LOG""",
            )
            with solara.Column(style="max-height:140px; overflow-y:auto; font-family:'Kode Mono',monospace; font-size:10px; gap:2px;"):
                entries = list(reversed(log_entries[-20:]))
                for i, entry in enumerate(entries):
                    is_consequence = "BUTTERFLY" in entry or "🦋" in entry
                    is_warning     = "⚠️" in entry or "💀" in entry or "🌩️" in entry
                    color = (COLORS["accent_purple"] if is_consequence else
                             COLORS["accent_amber"] if is_warning else
                             "#94a3b8")
                    border_color = (COLORS["accent_purple"] if is_consequence else
                                    COLORS["accent_amber"] if is_warning else
                                    "rgba(255,255,255,0.1)")
                    opacity = "1" if i == 0 else f"{max(0.4, 1 - i * 0.04):.2f}"
                    solara.HTML(
                        tag="div",
                        style=f"border-left:2px solid {border_color}; padding-left:6px; color:{color}; opacity:{opacity}; margin-bottom:2px;",
                        unsafe_innerHTML=entry,
                    )


# ─────────────────────────────────────────────────────────────────────────────
# Cyber Direction Pad (M#26 Sci-Fi D-Pad)
# ─────────────────────────────────────────────────────────────────────────────

@solara.component
def DirectionPad(on_move: Callable[[str], None]):
    btn_style = (
        f"background:rgba(255,255,255,0.06); border:1px solid rgba(34,211,238,0.3); border-radius:8px; "
        f"color:#ffffff; font-size:18px; font-weight:bold; cursor:pointer; width:42px; height:42px; "
        f"display:flex; align-items:center; justify-content:center; box-shadow:0 0 10px rgba(34,211,238,0.1); "
        f"transition:all 0.15s ease;"
    )

    with solara.Column(style="align-items:center; margin:6px 0;"):
        solara.HTML(
            tag="div",
            style=f"font-family:'Kode Mono',monospace; font-size:10px; font-weight:700; color:{COLORS['accent_cyan']}; letter-spacing:2px; text-transform:uppercase; margin-bottom:6px;",
            unsafe_innerHTML="🕹️ WASD / ARROWS",
        )
        with solara.Div(style="display:grid; grid-template-columns:repeat(3,44px); grid-template-rows:repeat(3,44px); gap:4px; justify-content:center;"):
            # Row 1: _, Up, _
            solara.HTML(tag="div", style="width:44px; height:44px;")
            solara.Button("▲", on_click=lambda: on_move("up"),    style=btn_style, classes=["btn-move-up"])
            solara.HTML(tag="div", style="width:44px; height:44px;")
            # Row 2: Left, _, Right
            solara.Button("◀", on_click=lambda: on_move("left"),  style=btn_style, classes=["btn-move-left"])
            solara.HTML(tag="div", style="width:44px; height:44px;")
            solara.Button("▶", on_click=lambda: on_move("right"), style=btn_style, classes=["btn-move-right"])
            # Row 3: _, Down, _
            solara.HTML(tag="div", style="width:44px; height:44px;")
            solara.Button("▼", on_click=lambda: on_move("down"),  style=btn_style, classes=["btn-move-down"])
            solara.HTML(tag="div", style="width:44px; height:44px;")


# ─────────────────────────────────────────────────────────────────────────────
# Cyber Interaction Panel
# ─────────────────────────────────────────────────────────────────────────────

@solara.component
def InteractionPanel(
    nearby_objects: List[Any],
    on_interact: Callable[[str], None],
    on_eat: Callable,
    on_drink: Callable,
    on_medicine: Callable,
    on_wait: Callable,
    on_hint: Callable,
    on_path: Callable[[Tuple], None],
    beacon_pos: Optional[Tuple[int, int]] = None,
):
    btn_sm = "background:rgba(255,255,255,0.06); border:1px solid rgba(255,255,255,0.15); border-radius:8px; color:#ffffff; padding:5px 9px; font-family:'Kode Mono',monospace; font-size:11px; font-weight:600; cursor:pointer; margin:2px;"

    with solara.Div(style="position:relative; margin-bottom:8px;"):
        solara.HTML(tag="div", style="position:relative; width:100%; height:0;", unsafe_innerHTML="""
            <div class="corner-tl"></div><div class="corner-tr"></div>
            <div class="corner-bl"></div><div class="corner-br"></div>
        """)
        with solara.Column(
            style=f"background:{COLORS['bg_panel']}; border:1px solid rgba(255,255,255,0.1); border-radius:12px; padding:12px; backdrop-filter:blur(16px);"
        ):
            solara.HTML(
                tag="div",
                style=f"font-family:'Kode Mono',monospace; font-weight:700; font-size:11px; letter-spacing:1.5px; color:{COLORS['accent_cyan']}; margin-bottom:8px; display:flex; align-items:center; gap:6px;",
                unsafe_innerHTML="""<span style="display:inline-block; width:6px; height:6px; border-radius:50%; background:#22d3ee; box-shadow:0 0 6px #22d3ee;"></span> ACTIONS""",
            )

            # Quick survival actions
            with solara.Row(style="flex-wrap:wrap; gap:3px; margin-bottom:8px;"):
                solara.Button("🍖 Eat (1)",      on_click=on_eat,      style=btn_sm, classes=["btn-action-eat"])
                solara.Button("💧 Drink (2)",    on_click=on_drink,    style=btn_sm, classes=["btn-action-drink"])
                solara.Button("💊 Med (3)",      on_click=on_medicine, style=btn_sm, classes=["btn-action-medicine"])
                solara.Button("⏭️ Wait (Spc)",  on_click=on_wait,     style=btn_sm, classes=["btn-action-wait"])
                solara.Button("💡 Hint (H)",     on_click=on_hint,     style=f"{btn_sm} border-color:rgba(168,85,247,0.4); color:#d8b4fe;", classes=["btn-action-hint"])

            # Path to beacon
            if beacon_pos:
                solara.Button(
                    f"📡 A* Path to Beacon ({beacon_pos[0]},{beacon_pos[1]})",
                    on_click=lambda: on_path(beacon_pos),
                    style=f"background:linear-gradient(135deg,rgba(124,58,237,0.3),rgba(79,70,229,0.3)); border:1px solid rgba(168,85,247,0.5); border-radius:8px; color:#ffffff; font-family:'Kode Mono',monospace; font-size:11px; font-weight:700; padding:6px; width:100%; cursor:pointer; margin-bottom:4px;",
                )

            # Nearby interactables
            if nearby_objects:
                solara.HTML(tag="hr", style="border:0; border-top:1px solid rgba(255,255,255,0.08); margin:6px 0;")
                solara.Text("Nearby Objects (E):", style=f"font-size:10px; font-weight:700; color:{COLORS['text_secondary']}; margin-bottom:4px;")
                for i, obj in enumerate(nearby_objects[:5]):
                    glow = OBJECT_GLOW.get(obj.obj_type, COLORS["accent_cyan"])
                    classes = ["btn-interact-first"] if i == 0 else []
                    solara.Button(
                        f"{obj.symbol} {obj.name}",
                        on_click=lambda oid=obj.obj_id: on_interact(oid),
                        style=f"background:rgba(255,255,255,0.04); border:1px solid {glow}55; border-radius:8px; color:#ffffff; padding:5px 8px; font-family:'Kode Mono',monospace; font-size:11px; cursor:pointer; width:100%; margin-bottom:3px; text-align:left;",
                        classes=classes,
                    )


# ─────────────────────────────────────────────────────────────────────────────
# Cyber Butterfly Effect Panel ("THE RIPPLE / CHAOS MATRIX")
# ─────────────────────────────────────────────────────────────────────────────

@solara.component
def ButterflyPanel(decisions: List[Dict[str, Any]]):
    with solara.Div(style="position:relative; margin-bottom:8px;"):
        solara.HTML(tag="div", style="position:relative; width:100%; height:0;", unsafe_innerHTML="""
            <div class="corner-purple-tl"></div><div class="corner-purple-tr"></div>
            <div class="corner-purple-bl"></div><div class="corner-purple-br"></div>
        """)
        with solara.Column(
            style=f"background:{COLORS['bg_panel']}; border:1px solid rgba(168,85,247,0.3); border-radius:12px; padding:12px; backdrop-filter:blur(16px);"
        ):
            solara.HTML(
                tag="div",
                style=f"font-family:'Kode Mono',monospace; font-weight:700; font-size:11px; letter-spacing:1.5px; color:{COLORS['accent_purple']}; margin-bottom:8px; display:flex; align-items:center; gap:6px;",
                unsafe_innerHTML="""<span style="display:inline-block; width:6px; height:6px; border-radius:50%; background:#a855f7; box-shadow:0 0 8px #a855f7;"></span> CHAOS MATRIX""",
            )
            if not decisions:
                solara.Text("No decisions recorded yet. Every action sets the ripple in motion.", style=f"color:{COLORS['text_muted']}; font-size:11px; font-style:italic;")
            else:
                with solara.Column(style="max-height:180px; overflow-y:auto; gap:6px;"):
                    for dec in decisions[-5:]:
                        with solara.Column(style=f"background:rgba(255,255,255,0.04); border:1px solid rgba(168,85,247,0.25); border-radius:8px; padding:6px 8px;"):
                            solara.HTML(
                                tag="div",
                                style="font-family:'Kode Mono',monospace; font-size:11px; font-weight:700; color:#fbbf24;",
                                unsafe_innerHTML=f"T{dec['turn']}: {dec['action'].replace('_',' ').title()}",
                            )
                            solara.Text(dec['desc'], style=f"font-size:10px; color:{COLORS['text_secondary']};")
                            if dec.get("events"):
                                with solara.Row(style="flex-wrap:wrap; align-items:center; margin-top:4px; gap:4px;"):
                                    for ev in dec["events"]:
                                        fired_color = COLORS["accent_red"] if ev["fired"] else COLORS["accent_purple"]
                                        label = f"T{ev['turn']}: {ev['desc'][:24]}…" if len(ev['desc']) > 24 else f"T{ev['turn']}: {ev['desc']}"
                                        solara.HTML(
                                            tag="span",
                                            style=f"background:{fired_color}22; border:1px solid {fired_color}55; border-radius:6px; padding:1px 5px; font-family:'Kode Mono',monospace; font-size:9px; font-weight:600; color:{fired_color};",
                                            unsafe_innerHTML=("⚡ " if ev["fired"] else "⏳ ") + label,
                                        )


# ─────────────────────────────────────────────────────────────────────────────
# Cyber Island Grid Renderer (M#26 Matrix Style)
# ─────────────────────────────────────────────────────────────────────────────

@solara.component
def IslandGrid(
    model,
    player_pos: Optional[Tuple[int, int]] = None,
    turn: int = 0,
    tick_val: int = 0,
    on_cell_click: Callable[[int, int], None] = None,
    cell_size: int = 34,
):
    width  = model.width
    height = model.height
    px, py = player_pos if player_pos is not None else (model.player.x, model.player.y)

    astar_set = set(model.astar_path)
    hazard_set = model.hazard_cells

    obj_map: Dict[Tuple[int, int], List] = {}
    for obj in model.objects.values():
        if obj.active and not obj.collected:
            obj_map.setdefault((obj.x, obj.y), []).append(obj)

    wildlife_map = {}
    for wa in model.wildlife:
        if wa.state != "gone":
            wildlife_map[(wa.x, wa.y)] = wa

    def _cell_content(x: int, y: int) -> str:
        if x == px and y == py:
            return "🧑"
        if (x, y) in wildlife_map:
            return "🦊"
        if (x, y) in obj_map:
            return obj_map[(x, y)][0].symbol
        terrain = model.get_terrain(x, y)
        return TERRAIN_SYMBOL.get(terrain, "·")

    cells_html = []
    for row_y in range(height - 1, -1, -1):
        for col_x in range(width):
            cx, cy = col_x, row_y
            content = _cell_content(cx, cy)
            terrain = model.get_terrain(cx, cy)
            bg = TERRAIN_BG.get(terrain, "#0d2011")

            is_player   = (cx == px and cy == py)
            is_hazard   = (cx, cy) in hazard_set
            is_path     = (cx, cy) in astar_set
            is_explored = model.is_explored(cx, cy)

            cell_style = (
                f"min-width:{cell_size}px; max-width:{cell_size}px; width:{cell_size}px; "
                f"height:{cell_size}px; border-radius:3px; padding:0; margin:0; "
                f"font-size:{cell_size - 14}px; background:{bg}; "
                f"border:1px solid rgba(255,255,255,0.05); "
                f"display:inline-flex; align-items:center; justify-content:center; "
                f"box-sizing:border-box; cursor:pointer; user-select:none; "
                f"transition:transform 0.1s;"
            )

            if not is_explored:
                cell_style += "filter:brightness(0.2) saturate(0.3);"
            if is_hazard:
                cell_style += f"box-shadow:inset 0 0 8px {COLORS['hazard_color']}; border-color:{COLORS['hazard_color']}66;"
            if is_path:
                cell_style += f"border:2px solid {COLORS['path_color']}; box-shadow:inset 0 0 6px {COLORS['path_color']}66;"
            if is_player:
                cell_style += f"box-shadow:0 0 16px {COLORS['player_color']}, 0 0 6px {COLORS['player_color']}; border:2px solid {COLORS['player_color']}; transform:scale(1.15); z-index:15;"

            cell_cls = "grid-cell grid-cell-player" if is_player else "grid-cell"
            cells_html.append(
                f'<div class="{cell_cls}" data-x="{cx}" data-y="{cy}" '
                f'onclick="if(window.onGridCellClick)window.onGridCellClick({cx},{cy})" '
                f'style="{cell_style}">{content}</div>'
            )

    grid_inner_html = (
        f'<div style="display:grid; grid-template-columns:repeat({width},{cell_size}px); '
        f'grid-template-rows:repeat({height},{cell_size}px); gap:1px; background:rgba(255,255,255,0.04); '
        f'border-radius:10px; overflow:hidden; border:2px solid rgba(34,211,238,0.3); box-shadow:0 0 30px rgba(0,0,0,0.7);">'
        + "".join(cells_html) + "</div>"
    )

    with solara.Div(style="overflow:auto; padding:6px; background:rgba(8,10,18,0.75); border:1px solid rgba(255,255,255,0.08); border-radius:14px; backdrop-filter:blur(16px); box-shadow:0 8px 32px rgba(0,0,0,0.6);"):
        solara.HTML(
            tag="div",
            unsafe_innerHTML=grid_inner_html,
        )


# ─────────────────────────────────────────────────────────────────────────────
# Cyber Victory Screen (M#26 Celebration)
# ─────────────────────────────────────────────────────────────────────────────

@solara.component
def VictoryScreen(stats: Dict[str, Any], on_restart: Callable):
    logo_uri = get_butterfly_logo_data_uri()
    with solara.Column(style="align-items:center; padding:40px 16px; min-height:85vh; justify-content:center;"):
        with solara.Div(style="position:relative; max-width:680px; width:100%;"):
            solara.HTML(tag="div", style="position:relative; width:100%; height:0;", unsafe_innerHTML="""
                <div class="corner-tl" style="width:16px; height:16px; border-width:3px;"></div>
                <div class="corner-tr" style="width:16px; height:16px; border-width:3px;"></div>
                <div class="corner-bl" style="width:16px; height:16px; border-width:3px;"></div>
                <div class="corner-br" style="width:16px; height:16px; border-width:3px;"></div>
            """)
            with solara.Column(
                style="background:rgba(8,10,18,0.92); border:1px solid rgba(16,185,129,0.5); border-radius:18px; padding:36px; text-align:center; box-shadow:0 0 60px rgba(16,185,129,0.25); backdrop-filter:blur(24px);"
            ):
                if logo_uri:
                    solara.HTML(
                        tag="div",
                        style="margin:0 auto 12px; display:flex; justify-content:center;",
                        unsafe_innerHTML=f'<img src="{logo_uri}" style="height:110px; width:auto; filter:drop-shadow(0 0 35px rgba(16,185,129,0.7));" alt="Butterfly" />',
                    )

                solara.HTML(
                    tag="div",
                    style="margin-bottom:8px;",
                    unsafe_innerHTML="""
                    <div style="font-family:'Kode Mono',monospace; font-size:46px; font-weight:800; letter-spacing:3px; background:linear-gradient(135deg,#34d399,#10b981,#059669); -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text;">
                        🏆 RESCUED!
                    </div>
                    <div style="font-family:'Kode Mono',monospace; font-size:14px; font-weight:600; color:#94a3b8; letter-spacing:1px; text-transform:uppercase; margin-top:4px;">
                        The beacon ignited. Your choices shaped your survival.
                    </div>
                    """,
                )

                solara.HTML(
                    tag="div",
                    style="display:grid; grid-template-columns:repeat(3,1fr); gap:10px; margin:24px 0; text-align:center;",
                    unsafe_innerHTML=f"""
                    <div style="background:rgba(255,255,255,0.04); border:1px solid rgba(255,255,255,0.1); border-radius:10px; padding:12px;">
                        <div style="font-family:'Kode Mono',monospace; font-size:10px; color:#94a3b8; text-transform:uppercase;">Turns Taken</div>
                        <div style="font-family:'Kode Mono',monospace; font-size:26px; font-weight:800; color:#ffffff;">{stats.get('turns_used','?')}</div>
                    </div>
                    <div style="background:rgba(255,255,255,0.04); border:1px solid rgba(255,255,255,0.1); border-radius:10px; padding:12px;">
                        <div style="font-family:'Kode Mono',monospace; font-size:10px; color:#94a3b8; text-transform:uppercase;">Final Health</div>
                        <div style="font-family:'Kode Mono',monospace; font-size:26px; font-weight:800; color:#10b981;">{stats.get('health','?')}</div>
                    </div>
                    <div style="background:rgba(255,255,255,0.04); border:1px solid rgba(255,255,255,0.1); border-radius:10px; padding:12px;">
                        <div style="font-family:'Kode Mono',monospace; font-size:10px; color:#94a3b8; text-transform:uppercase;">Cells Explored</div>
                        <div style="font-family:'Kode Mono',monospace; font-size:26px; font-weight:800; color:#22d3ee;">{stats.get('cells_explored','?')}</div>
                    </div>
                    <div style="background:rgba(255,255,255,0.04); border:1px solid rgba(255,255,255,0.1); border-radius:10px; padding:12px;">
                        <div style="font-family:'Kode Mono',monospace; font-size:10px; color:#94a3b8; text-transform:uppercase;">Resources</div>
                        <div style="font-family:'Kode Mono',monospace; font-size:26px; font-weight:800; color:#fbbf24;">{stats.get('resources','?')}</div>
                    </div>
                    <div style="background:rgba(255,255,255,0.04); border:1px solid rgba(255,255,255,0.1); border-radius:10px; padding:12px;">
                        <div style="font-family:'Kode Mono',monospace; font-size:10px; color:#94a3b8; text-transform:uppercase;">Decisions</div>
                        <div style="font-family:'Kode Mono',monospace; font-size:26px; font-weight:800; color:#c084fc;">{stats.get('decisions_made','?')}</div>
                    </div>
                    <div style="background:rgba(255,255,255,0.04); border:1px solid rgba(255,255,255,0.1); border-radius:10px; padding:12px;">
                        <div style="font-family:'Kode Mono',monospace; font-size:10px; color:#94a3b8; text-transform:uppercase;">Consequences</div>
                        <div style="font-family:'Kode Mono',monospace; font-size:26px; font-weight:800; color:#f87171;">{stats.get('events_fired','?')}</div>
                    </div>
                    """,
                )

                solara.Button(
                    "🔄 Run Another Simulation",
                    on_click=on_restart,
                    style="background:linear-gradient(135deg,#7c3aed,#4f46e5); border:1px solid rgba(255,255,255,0.2); border-radius:9999px; color:#fff; font-family:'Kode Mono',monospace; font-size:14px; font-weight:700; padding:14px 36px; cursor:pointer; box-shadow:0 0 30px rgba(124,58,237,0.5);",
                )


# ─────────────────────────────────────────────────────────────────────────────
# Cyber Defeat Screen
# ─────────────────────────────────────────────────────────────────────────────

@solara.component
def DefeatScreen(reason: str, stats: Dict[str, Any], on_restart: Callable):
    with solara.Column(style="align-items:center; padding:40px 16px; min-height:85vh; justify-content:center;"):
        with solara.Div(style="position:relative; max-width:620px; width:100%;"):
            solara.HTML(tag="div", style="position:relative; width:100%; height:0;", unsafe_innerHTML="""
                <div class="corner-tl" style="border-color:#ef4444; width:16px; height:16px; border-width:3px;"></div>
                <div class="corner-tr" style="border-color:#ef4444; width:16px; height:16px; border-width:3px;"></div>
                <div class="corner-bl" style="border-color:#ef4444; width:16px; height:16px; border-width:3px;"></div>
                <div class="corner-br" style="border-color:#ef4444; width:16px; height:16px; border-width:3px;"></div>
            """)
            with solara.Column(
                style="background:rgba(8,10,18,0.92); border:1px solid rgba(239,68,68,0.5); border-radius:18px; padding:36px; text-align:center; box-shadow:0 0 60px rgba(239,68,68,0.25); backdrop-filter:blur(24px);"
            ):
                solara.HTML(
                    tag="div",
                    style="margin-bottom:12px;",
                    unsafe_innerHTML=f"""
                    <div style="font-family:'Kode Mono',monospace; font-size:46px; font-weight:800; letter-spacing:3px; color:#ef4444; text-shadow:0 0 25px rgba(239,68,68,0.6);">
                        💀 SIMULATION TERMINATED
                    </div>
                    <div style="font-family:'Kode Mono',monospace; font-size:15px; font-weight:600; color:#fca5a5; margin-top:8px;">
                        {reason}
                    </div>
                    """,
                )

                solara.HTML(
                    tag="div",
                    style="background:rgba(255,255,255,0.04); border:1px solid rgba(255,255,255,0.1); border-radius:12px; padding:16px; margin:20px 0; text-align:center;",
                    unsafe_innerHTML=f"""
                    <div style="font-family:'Kode Mono',monospace; font-size:11px; color:#94a3b8; text-transform:uppercase;">Survival Duration</div>
                    <div style="font-family:'Kode Mono',monospace; font-size:32px; font-weight:800; color:#ffffff;">{stats.get('turns_used','?')} <span style="font-size:16px; color:#94a3b8;">TURNS</span></div>
                    <div style="font-family:'Kode Mono',monospace; font-size:12px; color:#94a3b8; margin-top:6px;">
                        {stats.get('cells_explored','?')} cells mapped &nbsp;•&nbsp; {stats.get('resources','?')} resources collected &nbsp;•&nbsp; {stats.get('decisions_made','?')} decisions logged
                    </div>
                    <div style="font-family:'Kode Mono',monospace; font-size:12px; color:#c084fc; font-style:italic; margin-top:10px;">
                        "The butterfly flutters its wings, and an unexpected tempest follows."
                    </div>
                    """,
                )

                solara.Button(
                    "🔄 Retry Simulation",
                    on_click=on_restart,
                    style="background:linear-gradient(135deg,#dc2626,#991b1b); border:1px solid rgba(255,255,255,0.2); border-radius:9999px; color:#fff; font-family:'Kode Mono',monospace; font-size:14px; font-weight:700; padding:14px 36px; cursor:pointer; box-shadow:0 0 30px rgba(220,38,38,0.5);",
                )
