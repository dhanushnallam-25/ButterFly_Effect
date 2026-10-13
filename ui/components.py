"""
Solara UI Components for Butterfly Effect: Island Survival.
"""
from __future__ import annotations
import solara
from typing import Any, Dict, List, Optional, Tuple, Callable

from model.world_entities import (
    ObjType, Terrain, OBJECT_SYMBOL, TERRAIN_SYMBOL,
    WALKABLE_TERRAIN
)
from ui.styles import TERRAIN_BG, TERRAIN_STYLE, OBJECT_GLOW, COLORS, get_butterfly_logo_data_uri


# ─────────────────────────────────────────────────────────────────────────────
# Stat bar component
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

    with solara.Row(style="align-items:center; gap:6px; margin-bottom:5px;"):
        solara.Text(f"{emoji} {label}", style=f"font-size:12px; color:{COLORS['text_secondary']}; width:64px; flex-shrink:0;")
        with solara.Column(style="flex:1;"):
            solara.HTML(
                tag="div",
                style=f"height:8px; background:{COLORS['bg_card']}; border-radius:4px; overflow:hidden; border:1px solid {COLORS['border']};",
                unsafe_innerHTML=f"<div style='height:100%; width:{pct}%; background:{bar_color}; border-radius:4px; transition:width 0.3s;'></div>",
            )
        solara.Text(f"{value}", style=f"font-family:'Kode Mono','Courier New',monospace; font-size:11px; width:32px; text-align:right; color:{COLORS['text_secondary']};")


# ─────────────────────────────────────────────────────────────────────────────
# Panel wrapper
# ─────────────────────────────────────────────────────────────────────────────

@solara.component
def Panel(title: str, children=[]):
    with solara.Column(
        style=f"background:{COLORS['bg_panel']}; border:1px solid {COLORS['border']}; border-radius:10px; padding:12px; margin-bottom:8px;"
    ):
        solara.Text(
            title,
            style=f"font-weight:700; font-size:12px; letter-spacing:1.5px; text-transform:uppercase; color:{COLORS['accent_cyan']}; margin-bottom:8px; padding-bottom:6px; border-bottom:1px solid {COLORS['border']};",
        )
        solara.display(*children)


# ─────────────────────────────────────────────────────────────────────────────
# Player stats panel
# ─────────────────────────────────────────────────────────────────────────────

@solara.component
def StatsPanel(player_status: Dict[str, Any], turns_remaining: int, mission_turns: int):
    hp     = player_status.get("health", 0)
    energy = player_status.get("energy", 0)
    hunger = player_status.get("hunger", 0)
    thirst = player_status.get("thirst", 0)

    with solara.Column(
        style=f"background:{COLORS['bg_panel']}; border:1px solid {COLORS['border']}; border-radius:10px; padding:12px; margin-bottom:8px;"
    ):
        solara.Text("⚔️ SURVIVAL", style=f"font-weight:700; font-size:12px; letter-spacing:1.5px; color:{COLORS['accent_cyan']}; margin-bottom:8px;")
        StatBar("Health",  hp,          100, COLORS["health_green"],  "❤️")
        StatBar("Energy",  energy,      100, COLORS["energy_blue"],   "⚡")
        StatBar("Hunger",  10 - hunger, 10,  COLORS["hunger_amber"],  "🍖")
        StatBar("Thirst",  10 - thirst, 10,  COLORS["thirst_cyan"],   "💧")

        solara.HTML(tag="hr", style=f"border:0; border-top:1px solid {COLORS['border']}; margin:6px 0;")

        timer_color = COLORS["accent_red"] if turns_remaining < 20 else (COLORS["accent_amber"] if turns_remaining < 40 else COLORS["accent_green"])
        solara.Text(
            f"⏱️ {turns_remaining} turns left",
            style=f"font-family:'Kode Mono','Courier New',monospace; font-size:20px; font-weight:bold; text-align:center; color:{timer_color}; display:block;",
        )


# ─────────────────────────────────────────────────────────────────────────────
# Inventory panel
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
    with solara.Column(
        style=f"background:{COLORS['bg_panel']}; border:1px solid {COLORS['border']}; border-radius:10px; padding:12px; margin-bottom:8px;"
    ):
        solara.Text(
            f"🎒 INVENTORY ({inv_used}/{inv_cap})",
            style=f"font-weight:700; font-size:12px; letter-spacing:1.5px; color:{COLORS['accent_cyan']}; margin-bottom:8px;",
        )
        if not inventory and not has_map and not has_battery:
            solara.Text("Empty", style=f"color:{COLORS['text_secondary']}; font-size:12px;")
        else:
            with solara.Row(style="flex-wrap:wrap; gap:4px;"):
                for item_key, count in inventory.items():
                    emoji = ITEM_EMOJI.get(item_key, "📦")
                    solara.HTML(
                        tag="span",
                        style=f"display:inline-flex; align-items:center; gap:3px; background:{COLORS['bg_card']}; border:1px solid {COLORS['border']}; border-radius:6px; padding:3px 8px; font-size:12px; color:{COLORS['text_primary']};",
                        unsafe_innerHTML=f"{emoji} {item_key.replace('_',' ')} ×{count}",
                    )


# ─────────────────────────────────────────────────────────────────────────────
# Objective banner
# ─────────────────────────────────────────────────────────────────────────────

@solara.component
def ObjectiveBanner(objective: str, storm_active: bool = False):
    with solara.Column(style="gap:4px; margin-bottom:8px;"):
        solara.HTML(
            tag="div",
            style=f"background:linear-gradient(135deg,#0d3026,#163b2a); border:1px solid #10b98166; border-radius:8px; padding:8px 12px; font-weight:600; font-size:14px; color:{COLORS['accent_green']};",
            unsafe_innerHTML=objective,
        )
        if storm_active:
            solara.HTML(
                tag="div",
                style=f"background:linear-gradient(135deg,#3d1a1a,#6b2a2a); border:1px solid {COLORS['accent_red']}; border-radius:8px; padding:6px 12px; color:{COLORS['accent_red']}; font-weight:600; font-size:12px; text-align:center;",
                unsafe_innerHTML="🌩️ STORM ACTIVE — Hazard zones are dangerous!",
            )


# ─────────────────────────────────────────────────────────────────────────────
# Event log
# ─────────────────────────────────────────────────────────────────────────────

@solara.component
def EventLog(log_entries: List[str]):
    with solara.Column(
        style=f"background:{COLORS['bg_panel']}; border:1px solid {COLORS['border']}; border-radius:10px; padding:10px; margin-bottom:8px;"
    ):
        solara.Text("📋 EVENT LOG", style=f"font-weight:700; font-size:12px; letter-spacing:1.5px; color:{COLORS['accent_cyan']}; margin-bottom:6px;")
        with solara.Column(style=f"max-height:150px; overflow-y:auto; font-family:'Kode Mono','Courier New',monospace; font-size:11px; gap:2px;"):
            entries = list(reversed(log_entries[-20:]))
            for i, entry in enumerate(entries):
                is_consequence = "BUTTERFLY" in entry or "🦋" in entry
                is_warning     = "⚠️" in entry or "💀" in entry or "🌩️" in entry
                color = (COLORS["accent_purple"] if is_consequence else
                         COLORS["accent_amber"] if is_warning else
                         COLORS["text_secondary"])
                border_color = (COLORS["accent_purple"] if is_consequence else
                                COLORS["accent_amber"] if is_warning else
                                COLORS["border"])
                opacity = "1" if i == 0 else f"{max(0.4, 1 - i * 0.04):.2f}"
                solara.HTML(
                    tag="div",
                    style=f"border-left:2px solid {border_color}; padding-left:6px; color:{color}; opacity:{opacity}; margin-bottom:2px;",
                    unsafe_innerHTML=entry,
                )


# ─────────────────────────────────────────────────────────────────────────────
# Direction pad
# ─────────────────────────────────────────────────────────────────────────────

@solara.component
def DirectionPad(on_move: Callable[[str], None]):
    btn_style = f"background:{COLORS['bg_card']}; border:1px solid {COLORS['border']}; border-radius:6px; color:{COLORS['text_primary']}; font-size:18px; cursor:pointer; width:40px; height:40px; display:flex; align-items:center; justify-content:center;"

    with solara.Column(style="align-items:center; margin:8px 0;"):
        solara.Text("🕹️ MOVE", style=f"font-size:11px; color:{COLORS['text_secondary']}; letter-spacing:1px; text-transform:uppercase; margin-bottom:6px;")
        with solara.Div(style="display:grid; grid-template-columns:repeat(3,42px); grid-template-rows:repeat(3,42px); gap:3px; justify-content:center;"):
            # Row 1: _, Up, _
            solara.HTML(tag="div", style="width:42px; height:42px;")
            solara.Button("▲", on_click=lambda: on_move("up"),    style=btn_style, classes=["btn-move-up"])
            solara.HTML(tag="div", style="width:42px; height:42px;")
            # Row 2: Left, _, Right
            solara.Button("◀", on_click=lambda: on_move("left"),  style=btn_style, classes=["btn-move-left"])
            solara.HTML(tag="div", style="width:42px; height:42px;")
            solara.Button("▶", on_click=lambda: on_move("right"), style=btn_style, classes=["btn-move-right"])
            # Row 3: _, Down, _
            solara.HTML(tag="div", style="width:42px; height:42px;")
            solara.Button("▼", on_click=lambda: on_move("down"),  style=btn_style, classes=["btn-move-down"])
            solara.HTML(tag="div", style="width:42px; height:42px;")


# ─────────────────────────────────────────────────────────────────────────────
# Interaction panel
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
    on_simulate_step: Optional[Callable] = None,
    on_simulate_toggle: Optional[Callable] = None,
    on_simulate_start: Optional[Callable] = None,
    on_simulate_stop: Optional[Callable] = None,
    is_simulating: bool = False,
):
    btn_sm = f"background:{COLORS['bg_card']}; border:1px solid {COLORS['border']}; border-radius:6px; color:{COLORS['text_primary']}; padding:5px 10px; font-size:12px; cursor:pointer; margin:2px;"

    with solara.Column(
        style=f"background:{COLORS['bg_panel']}; border:1px solid {COLORS['border']}; border-radius:10px; padding:10px; margin-bottom:8px;"
    ):
        solara.Text("🤝 ACTIONS", style=f"font-weight:700; font-size:12px; letter-spacing:1.5px; color:{COLORS['accent_cyan']}; margin-bottom:8px;")

        # Survival quick actions
        with solara.Row(style="flex-wrap:wrap; gap:4px; margin-bottom:8px;"):
            solara.Button("🍖 Eat",      on_click=on_eat,      style=btn_sm, classes=["btn-action-eat"])
            solara.Button("💧 Drink",    on_click=on_drink,    style=btn_sm, classes=["btn-action-drink"])
            solara.Button("💊 Medicine", on_click=on_medicine, style=btn_sm, classes=["btn-action-medicine"])
            solara.Button("⏭️ Wait",     on_click=on_wait,     style=btn_sm, classes=["btn-action-wait"])
            solara.Button("💡 AI Help",  on_click=on_hint,     style=btn_sm, classes=["btn-action-hint", "btn-action-help"])

        # Path to beacon
        if beacon_pos:
            solara.Button(
                f"📡 Path to Beacon ({beacon_pos[0]},{beacon_pos[1]})",
                on_click=lambda: on_path(beacon_pos),
                style=f"{btn_sm} width:100%;",
            )

        # AI Simulation section
        solara.HTML(tag="hr", style=f"border:0; border-top:1px solid {COLORS['border']}; margin:8px 0 6px 0;")
        solara.Text("⚡ A* SIMULATION", style=f"font-weight:700; font-size:11px; letter-spacing:1.5px; color:{COLORS['accent_amber']}; margin-bottom:6px;")

        if is_simulating:
            def handle_click_stop():
                if on_simulate_stop:
                    on_simulate_stop()
                elif on_simulate_toggle:
                    on_simulate_toggle()

            solara.Button(
                "⏹️ Stop Simulation",
                on_click=handle_click_stop,
                style=f"background:linear-gradient(135deg,#ef4444,#dc2626); border:2px solid #f87171; border-radius:6px; color:#fff; padding:8px 10px; font-size:13px; font-weight:700; cursor:pointer; width:100%; box-shadow:0 0 16px rgba(239,68,68,0.7); margin-bottom:4px;",
                classes=["btn-action-simulate", "btn-action-stop-sim"],
            )
        else:
            def handle_click_start():
                if on_simulate_start:
                    on_simulate_start()
                elif on_simulate_toggle:
                    on_simulate_toggle()

            solara.Button(
                "🤖 Auto-Run (A*)",
                on_click=handle_click_start,
                style=f"background:linear-gradient(135deg,#7c3aed,#22d3ee); border:1px solid #38bdf8; border-radius:6px; color:#fff; padding:7px 10px; font-size:12px; font-weight:700; cursor:pointer; width:100%; box-shadow:0 0 14px rgba(124,58,237,0.4); margin-bottom:4px;",
                classes=["btn-action-simulate", "btn-action-start-sim"],
            )

        if on_simulate_step and not is_simulating:
            solara.Button("⏭️ 1 Step (AI)", on_click=on_simulate_step, style=f"{btn_sm} width:100%; text-align:center; margin-bottom:4px;", classes=["btn-action-sim-step"])

        # Nearby interactables
        if nearby_objects:
            solara.HTML(tag="hr", style=f"border:0; border-top:1px solid {COLORS['border']}; margin:6px 0;")
            solara.Text("Nearby:", style=f"font-size:11px; color:{COLORS['text_secondary']}; margin-bottom:4px;")
            for i, obj in enumerate(nearby_objects[:6]):   # cap at 6
                glow = OBJECT_GLOW.get(obj.obj_type, COLORS["border"])
                classes = ["btn-interact-first"] if i == 0 else []
                solara.Button(
                    f"{obj.symbol} {obj.name}",
                    on_click=lambda oid=obj.obj_id: on_interact(oid),
                    style=f"background:{COLORS['bg_card']}; border:1px solid {glow}44; border-radius:6px; color:{COLORS['text_primary']}; padding:5px 10px; font-size:12px; cursor:pointer; width:100%; margin-bottom:3px; text-align:left;",
                    classes=classes,
                )


# ─────────────────────────────────────────────────────────────────────────────
# Butterfly Effect panel
# ─────────────────────────────────────────────────────────────────────────────

@solara.component
def ButterflyPanel(decisions: List[Dict[str, Any]]):
    with solara.Column(
        style=f"background:{COLORS['bg_panel']}; border:1px solid {COLORS['border']}; border-radius:10px; padding:10px; margin-bottom:8px;"
    ):
        solara.Text("🦋 BUTTERFLY EFFECT", style=f"font-weight:700; font-size:12px; letter-spacing:1.5px; color:{COLORS['accent_purple']}; margin-bottom:8px;")
        if not decisions:
            solara.Text("No significant decisions yet.", style=f"color:{COLORS['text_secondary']}; font-size:11px;")
        else:
            with solara.Column(style="max-height:200px; overflow-y:auto; gap:8px;"):
                for dec in decisions[-5:]:  # show last 5
                    with solara.Column(style=f"background:{COLORS['bg_card']}; border:1px solid {COLORS['border']}; border-radius:6px; padding:6px;"):
                        solara.Text(f"T{dec['turn']}: {dec['action']}", style=f"font-size:11px; font-weight:600; color:{COLORS['accent_amber']};")
                        solara.Text(dec['desc'], style=f"font-size:10px; color:{COLORS['text_secondary']};")
                        # chain arrows
                        if dec.get("events"):
                            with solara.Row(style="flex-wrap:wrap; align-items:center; margin-top:4px;"):
                                solara.HTML(
                                    tag="span",
                                    style=f"background:{COLORS['accent_amber']}22; border:1px solid {COLORS['accent_amber']}44; border-radius:8px; padding:2px 6px; font-size:10px; color:{COLORS['accent_amber']};",
                                    unsafe_innerHTML=dec['action'].replace('_',' ').title(),
                                )
                                for ev in dec["events"]:
                                    fired_color = COLORS["accent_red"] if ev["fired"] else COLORS["text_secondary"]
                                    solara.HTML(tag="span", style=f"color:{COLORS['text_secondary']}; margin:0 4px;", unsafe_innerHTML="→")
                                    label = f"T{ev['turn']}: {ev['desc'][:30]}…" if len(ev['desc']) > 30 else f"T{ev['turn']}: {ev['desc']}"
                                    solara.HTML(
                                        tag="span",
                                        style=f"background:{fired_color}22; border:1px solid {fired_color}44; border-radius:8px; padding:2px 6px; font-size:10px; color:{fired_color};",
                                        unsafe_innerHTML="⚡ " + label if ev["fired"] else "⏳ " + label,
                                    )


# ─────────────────────────────────────────────────────────────────────────────
# Island grid renderer
# ─────────────────────────────────────────────────────────────────────────────

@solara.component
def IslandGrid(
    model,
    player_pos: Optional[Tuple[int, int]] = None,
    turn: int = 0,
    tick_val: int = 0,
    on_cell_click: Callable[[int, int], None] = None,
    cell_size: int = 38,
):
    width  = model.width
    height = model.height
    px, py = player_pos if player_pos is not None else (model.player.x, model.player.y)

    # Build lookup maps
    astar_set = set(model.astar_path)
    hazard_set = model.hazard_cells

    # Object map: (x,y) → list of WorldObject
    obj_map: Dict[Tuple[int, int], List] = {}
    for obj in model.objects.values():
        if obj.active and not obj.collected:
            key = (obj.x, obj.y)
            obj_map.setdefault(key, []).append(obj)

    # Wildlife map: (x,y) → WildlifeAgent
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
            top_obj = obj_map[(x, y)][0]
            return top_obj.symbol
        terrain = model.get_terrain(x, y)
        return TERRAIN_SYMBOL.get(terrain, "·")

    cells_html = []
    for row_y in range(height - 1, -1, -1):
        for col_x in range(width):
            cx, cy = col_x, row_y
            content = _cell_content(cx, cy)
            terrain = model.get_terrain(cx, cy)
            
            t_info = TERRAIN_STYLE.get(terrain, TERRAIN_STYLE.get("grass", {}))
            bg = t_info.get("bg", TERRAIN_BG.get(terrain, "#103f24"))
            border_cell = t_info.get("border", f"1px solid {COLORS['grid_line']}")
            font_color = t_info.get("color", COLORS['text_primary'])
            shadow_cell = t_info.get("shadow", "none")

            is_player   = (cx == px and cy == py)
            is_hazard   = (cx, cy) in hazard_set
            is_path     = (cx, cy) in astar_set
            is_explored = model.is_explored(cx, cy)

            is_entity = (content not in ("·", "≈", "♣", "▲", "░", "~", "─", "█"))
            font_sz = (cell_size - 16) if not is_entity else (cell_size - 14)

            cell_style = (
                f"min-width:{cell_size}px; max-width:{cell_size}px; width:{cell_size}px; "
                f"height:{cell_size}px; border-radius:4px; padding:0; margin:0; "
                f"font-size:{font_sz}px; color:{font_color}; background:{bg}; "
                f"border:{border_cell}; box-shadow:{shadow_cell}; "
                f"display:inline-flex; align-items:center; justify-content:center; "
                f"box-sizing:border-box; cursor:pointer; user-select:none; "
                f"transition:transform 0.12s ease, filter 0.12s ease;"
            )
            if not is_explored:
                cell_style += "filter:brightness(0.32) saturate(0.5); opacity:0.88;"
            if is_hazard:
                cell_style += f"box-shadow:inset 0 0 10px {COLORS['hazard_color']}, 0 0 8px rgba(239,68,68,0.5); border:1.5px solid {COLORS['hazard_color']};"
            if is_path:
                cell_style += f"border:2px solid {COLORS['path_color']}; box-shadow:0 0 8px rgba(192,132,252,0.6), inset 0 0 6px {COLORS['path_color']}55; z-index:5;"
            if is_player:
                cell_style += f"box-shadow:0 0 16px {COLORS['player_color']}, 0 0 6px {COLORS['player_color']}; border:2px solid {COLORS['player_color']}; font-weight:bold; transform:scale(1.15); z-index:15;"

            cell_cls = "grid-cell grid-cell-player" if is_player else "grid-cell"
            cells_html.append(
                f'<div class="{cell_cls}" data-x="{cx}" data-y="{cy}" '
                f'onclick="if(window.onGridCellClick)window.onGridCellClick({cx},{cy})" '
                f'style="{cell_style}">{content}</div>'
            )

    grid_inner_html = (
        f'<div style="display:grid; grid-template-columns:repeat({width},{cell_size}px); '
        f'grid-template-rows:repeat({height},{cell_size}px); gap:1px; background:rgba(255,255,255,0.06); '
        f'border-radius:10px; overflow:hidden; border:2px solid {COLORS["border"]}; box-shadow:0 12px 36px rgba(0,0,0,0.65), 0 0 20px rgba(124,58,237,0.15);">'
        + "".join(cells_html) + "</div>"
        f'<div style="display:flex; justify-content:center; gap:12px; margin-top:8px; font-size:11px; font-family:\'Kode Mono\',sans-serif; color:rgba(255,255,255,0.7); flex-wrap:wrap;">'
        f'<span><span style="color:#38bdf8; font-weight:700;">≈</span> Water</span>'
        f'<span><span style="color:#34d399; font-weight:700;">·</span> Grass</span>'
        f'<span><span style="color:#10b981; font-weight:700;">♣</span> Forest</span>'
        f'<span><span style="color:#fbbf24; font-weight:700;">░</span> Sand</span>'
        f'<span><span style="color:#c084fc; font-weight:700;">▲</span> Mountain</span>'
        f'<span><span style="color:#94a3b8; font-weight:700;">█</span> Cliff</span>'
        f'<span><span style="color:#f59e0b; font-weight:700;">~</span> Mud</span>'
        f'<span><span style="color:#e9d5ff; font-weight:700;">─</span> Path</span>'
        f'</div>'
    )

    with solara.Div(style=f"overflow:auto; padding:6px; background:{COLORS['bg_secondary']}; border-radius:14px; border:1px solid {COLORS['border']};"):
        solara.HTML(
            tag="div",
            unsafe_innerHTML=grid_inner_html,
        )


# ─────────────────────────────────────────────────────────────────────────────
# Victory screen
# ─────────────────────────────────────────────────────────────────────────────

@solara.component
def VictoryScreen(stats: Dict[str, Any], on_restart: Callable):
    turns_used = stats.get("turns_used") if stats.get("turns_used") is not None else stats.get("turn", 0)
    health_rem = stats.get("health", 0)
    explored = stats.get("cells_explored", 0)
    resources = stats.get("resources", 0)
    decisions = stats.get("decisions_made", 0)
    consequences = stats.get("events_fired", 0)

    with solara.Column(style="align-items:center; padding:40px; min-height:80vh; justify-content:center;"):
        solara.HTML(
            tag="div",
            style=f"background:radial-gradient(ellipse at center,#0d1117 0%,#000 100%); border:2px solid {COLORS['accent_green']}; box-shadow: 0 0 40px {COLORS['accent_green']}44; border-radius:16px; padding:40px; text-align:center; max-width:620px;",
            unsafe_innerHTML=f"""
                <div style='font-family:Rajdhani,sans-serif; font-size:52px; font-weight:700; letter-spacing:3px; color:{COLORS["accent_green"]}; margin-bottom:8px;'>🏆 RESCUED!</div>
                <div style='font-size:18px; color:{COLORS["text_secondary"]}; margin-bottom:24px;'>Every choice led you here.</div>
                <div style='display:grid; grid-template-columns:1fr 1fr; gap:12px; margin-bottom:24px; text-align:left;'>
                    <div style='background:{COLORS["bg_card"]}; border:1px solid {COLORS["border"]}; border-radius:8px; padding:12px;'>
                        <div style='color:{COLORS["text_secondary"]}; font-size:11px; text-transform:uppercase;'>Turns Used</div>
                        <div style='font-size:24px; font-weight:bold; color:{COLORS["text_primary"]};'>{turns_used}</div>
                    </div>
                    <div style='background:{COLORS["bg_card"]}; border:1px solid {COLORS["border"]}; border-radius:8px; padding:12px;'>
                        <div style='color:{COLORS["text_secondary"]}; font-size:11px; text-transform:uppercase;'>Health Remaining</div>
                        <div style='font-size:24px; font-weight:bold; color:{COLORS["health_green"]};'>{health_rem}</div>
                    </div>
                    <div style='background:{COLORS["bg_card"]}; border:1px solid {COLORS["border"]}; border-radius:8px; padding:12px;'>
                        <div style='color:{COLORS["text_secondary"]}; font-size:11px; text-transform:uppercase;'>Cells Explored</div>
                        <div style='font-size:24px; font-weight:bold; color:{COLORS["accent_cyan"]};'>{explored}</div>
                    </div>
                    <div style='background:{COLORS["bg_card"]}; border:1px solid {COLORS["border"]}; border-radius:8px; padding:12px;'>
                        <div style='color:{COLORS["text_secondary"]}; font-size:11px; text-transform:uppercase;'>Resources Collected</div>
                        <div style='font-size:24px; font-weight:bold; color:{COLORS["accent_amber"]};'>{resources}</div>
                    </div>
                    <div style='background:{COLORS["bg_card"]}; border:1px solid {COLORS["border"]}; border-radius:8px; padding:12px;'>
                        <div style='color:{COLORS["text_secondary"]}; font-size:11px; text-transform:uppercase;'>Decisions Made</div>
                        <div style='font-size:24px; font-weight:bold; color:{COLORS["accent_purple"]};'>{decisions}</div>
                    </div>
                    <div style='background:{COLORS["bg_card"]}; border:1px solid {COLORS["border"]}; border-radius:8px; padding:12px;'>
                        <div style='color:{COLORS["text_secondary"]}; font-size:11px; text-transform:uppercase;'>Consequences Fired</div>
                        <div style='font-size:24px; font-weight:bold; color:{COLORS["accent_red"]};'>{consequences}</div>
                    </div>
                </div>
            """,
        )
        solara.Button(
            "🔄 Play Again",
            on_click=on_restart,
            style=f"background:linear-gradient(135deg,#1a4731,#10b981); border:none; border-radius:8px; color:#fff; padding:12px 32px; font-size:16px; font-weight:600; cursor:pointer; margin-top:16px;",
        )


# ─────────────────────────────────────────────────────────────────────────────
# Defeat screen
# ─────────────────────────────────────────────────────────────────────────────

@solara.component
def DefeatScreen(reason: str, stats: Dict[str, Any], on_restart: Callable):
    turns_used = stats.get("turns_used") if stats.get("turns_used") is not None else stats.get("turn", 0)
    explored = stats.get("cells_explored", 0)
    resources = stats.get("resources", 0)
    decisions = stats.get("decisions_made", 0)

    with solara.Column(style="align-items:center; padding:40px; min-height:80vh; justify-content:center;"):
        solara.HTML(
            tag="div",
            style=f"background:radial-gradient(ellipse at center,#0d1117 0%,#000 100%); border:2px solid {COLORS['accent_red']}; box-shadow: 0 0 40px {COLORS['accent_red']}44; border-radius:16px; padding:40px; text-align:center; max-width:580px;",
            unsafe_innerHTML=f"""
                <div style='font-family:Rajdhani,sans-serif; font-size:52px; font-weight:700; letter-spacing:3px; color:{COLORS["accent_red"]}; margin-bottom:8px;'>💀 GAME OVER</div>
                <div style='font-size:16px; color:{COLORS["text_secondary"]}; margin-bottom:16px;'>{reason}</div>
                <div style='background:{COLORS["bg_card"]}; border:1px solid {COLORS["border"]}; border-radius:8px; padding:16px; margin-bottom:20px; text-align:left;'>
                    <div style='font-size:12px; color:{COLORS["text_secondary"]}; margin-bottom:8px;'>YOU SURVIVED</div>
                    <div style='font-size:28px; font-weight:bold; color:{COLORS["text_primary"]};'>{turns_used} turns</div>
                    <div style='font-size:13px; color:{COLORS["text_secondary"]}; margin-top:4px;'>
                        {explored} cells explored &nbsp;|&nbsp;
                        {resources} resources collected &nbsp;|&nbsp;
                        {decisions} decisions recorded
                    </div>
                </div>
                <div style='font-size:13px; color:{COLORS["accent_amber"]}; font-style:italic; margin-bottom:16px;'>
                    "In survival, every choice echoes forward. What would you do differently?"
                </div>
            """,
        )
        solara.Button(
            "🔄 Try Again",
            on_click=on_restart,
            style=f"background:linear-gradient(135deg,#8b0000,#ef4444); border:none; border-radius:8px; color:#fff; padding:12px 32px; font-size:16px; font-weight:600; cursor:pointer;",
        )
