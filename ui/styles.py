"""
CSS Styles for Butterfly Effect: Island Survival.
Theme: Cyberpunk grid background, Kode Mono & Rajdhani fonts, Hackathon neon palette.
"""

import base64
from pathlib import Path

# ─────────────────────────────────────────────────────────────────────────────
# Design tokens
# ─────────────────────────────────────────────────────────────────────────────

COLORS = {
    "bg_primary":    "#050508",         # Deep obsidian void
    "bg_secondary":  "#090d18",         # Dark surface
    "bg_panel":      "#0d111d",         # Panel background
    "bg_card":       "#131826",         # Card background
    "border":        "rgba(255, 255, 255, 0.12)", # Glass border
    "text_primary":  "#ffffff",         # Pure white
    "text_secondary":"#94a3b8",         # Slate 400
    "accent_green":  "#10b981",         # Emerald green
    "accent_amber":  "#f59e0b",         # Amber
    "accent_cyan":   "#22d3ee",         # Neon cyan
    "accent_red":    "#ef4444",         # Red
    "accent_purple": "#a855f7",         # Purple
    "health_green":  "#10b981",
    "energy_blue":   "#38bdf8",
    "hunger_amber":  "#f59e0b",
    "thirst_cyan":   "#22d3ee",
    "grid_line":     "rgba(255, 255, 255, 0.08)",
    "player_color":  "#22d3ee",         # Cyan player aura
    "hazard_color":  "#ef4444",
    "path_color":    "#c084fc",         # Purple A* path
}


def get_butterfly_logo_data_uri() -> str:
    """Load about_us.webp as a base64 data URI."""
    try:
        path = Path(__file__).parent / "about_us.webp"
        if path.exists():
            data = base64.b64encode(path.read_bytes()).decode("ascii")
            return f"data:image/webp;base64,{data}"
    except Exception:
        pass
    return ""


def get_matrix_grid_data_uri() -> str:
    """Load matrix_grid.webp as a base64 data URI."""
    try:
        for p in [Path(__file__).parent / "matrix_grid.webp", Path(__file__).parent / "bg_grid_preview.png"]:
            if p.exists():
                data = base64.b64encode(p.read_bytes()).decode("ascii")
                mime = "image/webp" if p.suffix == ".webp" else "image/png"
                return f"data:{mime};base64,{data}"
    except Exception:
        pass
    return ""


_GRID_BG_URI = get_matrix_grid_data_uri()

# ─────────────────────────────────────────────────────────────────────────────
# Global CSS injected into the page (High-visibility cyber grid theme)
# ─────────────────────────────────────────────────────────────────────────────

GLOBAL_CSS = f"""
@import url('https://fonts.googleapis.com/css2?family=Kode+Mono:wght@400;600;700&family=Rajdhani:wght@400;600;700&family=Share+Tech+Mono&family=Inter:wght@400;500;600&display=swap');

*, *::before, *::after {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
}}

html, body, .v-application, .theme--light.v-application, .theme--dark.v-application, .v-application--wrap {{
    background-color: {COLORS['bg_primary']} !important;
    background-image: 
        radial-gradient(circle at 12% 18%, rgba(124, 58, 237, 0.14) 0%, transparent 50%),
        radial-gradient(circle at 88% 45%, rgba(34, 211, 238, 0.08) 0%, transparent 50%) !important;
    background-size: 100% 100%, 100% 100% !important;
    background-repeat: no-repeat !important;
    background-position: center center !important;
    color: {COLORS['text_primary']} !important;
    font-family: 'Inter', sans-serif;
}}

/* ── Prevent Vuetify v-sheet from painting white boxes ── */
.v-application .v-sheet,
.theme--light.v-sheet,
.theme--dark.v-sheet,
.v-sheet:not(.v-card) {{
    background-color: transparent !important;
}}

/* ── Scrollbar ── */
::-webkit-scrollbar {{ width: 6px; height: 6px; }}
::-webkit-scrollbar-track {{ background: {COLORS['bg_secondary']}; }}
::-webkit-scrollbar-thumb {{ background: rgba(168, 85, 247, 0.3); border-radius: 3px; }}

/* ── Panels ── */
.game-panel {{
    background: {COLORS['bg_panel']};
    border: 1px solid {COLORS['border']};
    border-radius: 10px;
    padding: 12px;
    margin-bottom: 8px;
}}

.game-panel-title {{
    font-family: 'Kode Mono', 'Rajdhani', sans-serif;
    font-weight: 700;
    font-size: 13px;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    color: {COLORS['accent_cyan']};
    margin-bottom: 8px;
    padding-bottom: 4px;
    border-bottom: 1px solid {COLORS['border']};
}}

/* ── Stat bars ── */
.stat-row {{
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 6px;
}}
.stat-label {{
    font-size: 12px;
    color: {COLORS['text_secondary']};
    width: 56px;
    flex-shrink: 0;
}}
.stat-bar-outer {{
    flex: 1;
    height: 8px;
    background: {COLORS['bg_card']};
    border-radius: 4px;
    overflow: hidden;
    border: 1px solid {COLORS['border']};
}}
.stat-bar-inner {{
    height: 100%;
    border-radius: 4px;
    transition: width 0.3s ease;
}}
.stat-value {{
    font-family: 'Kode Mono', monospace;
    font-size: 11px;
    width: 36px;
    text-align: right;
    color: {COLORS['text_secondary']};
}}

/* ── Grid ── */
.island-grid-wrapper {{
    overflow: auto;
    border-radius: 10px;
    border: 2px solid {COLORS['border']};
    background: {COLORS['bg_secondary']};
    padding: 4px;
}}
.island-grid {{
    display: grid;
    gap: 1px;
    background: {COLORS['grid_line']};
}}
.grid-cell {{
    display: flex;
    align-items: center;
    justify-content: center;
    width: 36px;
    height: 36px;
    border-radius: 3px;
    cursor: pointer;
    font-size: 16px;
    position: relative;
    transition: filter 0.15s ease, transform 0.1s ease;
    user-select: none;
}}
.grid-cell:hover {{
    filter: brightness(1.4);
    transform: scale(1.05);
    z-index: 5;
}}
.grid-cell.player-cell, .grid-cell.grid-cell-player {{
    box-shadow: 0 0 12px {COLORS['player_color']}, 0 0 4px {COLORS['player_color']};
    z-index: 10;
}}
.grid-cell.hazard-cell {{
    animation: hazard-pulse 1.2s ease-in-out infinite;
}}
.grid-cell.astar-path {{
    border: 2px solid {COLORS['path_color']};
    box-shadow: inset 0 0 4px {COLORS['path_color']}44;
}}
.grid-cell.unexplored {{
    filter: brightness(0.25) saturate(0.4);
}}
@keyframes hazard-pulse {{
    0%, 100% {{ box-shadow: 0 0 6px {COLORS['hazard_color']}; }}
    50% {{ box-shadow: 0 0 14px {COLORS['hazard_color']}, 0 0 6px #ff000055; }}
}}

/* ── Buttons ── */
.game-btn {{
    background: {COLORS['bg_card']};
    border: 1px solid {COLORS['border']};
    border-radius: 6px;
    color: {COLORS['text_primary']};
    padding: 6px 12px;
    font-size: 13px;
    cursor: pointer;
    transition: all 0.15s ease;
    font-family: 'Inter', sans-serif;
}}
.game-btn:hover {{
    background: {COLORS['border']};
    border-color: {COLORS['accent_cyan']};
    color: {COLORS['accent_cyan']};
}}
.game-btn:active {{
    transform: scale(0.96);
}}
.game-btn.primary {{
    background: linear-gradient(135deg, #7c3aed, #a855f7);
    border-color: #a855f7;
    color: #fff;
    font-weight: 600;
}}
.game-btn.danger {{
    background: linear-gradient(135deg, #8b0000, #f85149);
    border-color: #f85149;
    color: #fff;
}}
.game-btn.success {{
    background: linear-gradient(135deg, #1a4731, #10b981);
    border-color: #10b981;
    color: #fff;
}}

/* ── Event log ── */
.event-log {{
    max-height: 160px;
    overflow-y: auto;
    padding: 6px;
    font-family: 'Kode Mono', monospace;
    font-size: 11px;
    line-height: 1.7;
    color: {COLORS['text_secondary']};
}}
.event-log-entry {{
    border-left: 2px solid {COLORS['border']};
    padding-left: 6px;
    margin-bottom: 2px;
    transition: border-color 0.2s;
}}
.event-log-entry.consequence {{
    border-left-color: {COLORS['accent_purple']};
    color: {COLORS['accent_purple']};
}}
.event-log-entry.warning {{
    border-left-color: {COLORS['accent_amber']};
    color: {COLORS['accent_amber']};
}}

/* ── Butterfly chain ── */
.chain-node {{
    display: inline-flex;
    align-items: center;
    gap: 4px;
    padding: 3px 8px;
    border-radius: 12px;
    font-size: 11px;
    font-weight: 600;
}}
.chain-arrow {{
    color: {COLORS['text_secondary']};
    font-size: 13px;
    margin: 0 4px;
}}

/* ── Objective banner ── */
.objective-banner {{
    background: linear-gradient(135deg, #0d3026, #163b2a);
    border: 1px solid #10b98166;
    border-radius: 8px;
    padding: 8px 12px;
    font-family: 'Kode Mono', 'Rajdhani', sans-serif;
    font-size: 15px;
    font-weight: 600;
    color: {COLORS['accent_green']};
    letter-spacing: 0.5px;
}}

/* ── Timer ── */
.timer-display {{
    font-family: 'Kode Mono', monospace;
    font-size: 24px;
    font-weight: bold;
    text-align: center;
    padding: 4px 0;
}}
.timer-urgent {{
    color: {COLORS['accent_red']};
    animation: timer-blink 0.8s ease-in-out infinite;
}}
@keyframes timer-blink {{
    0%, 100% {{ opacity: 1; }}
    50% {{ opacity: 0.5; }}
}}

/* ── Victory / Defeat screens ── */
.end-screen {{
    background: radial-gradient(ellipse at center, #0d1117 0%, #000 100%);
    border: 2px solid;
    border-radius: 16px;
    padding: 40px;
    text-align: center;
    max-width: 600px;
    margin: 0 auto;
}}
.end-screen.victory {{
    border-color: {COLORS['accent_green']};
    box-shadow: 0 0 40px {COLORS['accent_green']}44;
}}
.end-screen.defeat {{
    border-color: {COLORS['accent_red']};
    box-shadow: 0 0 40px {COLORS['accent_red']}44;
}}
.end-title {{
    font-family: 'Kode Mono', 'Rajdhani', sans-serif;
    font-size: 48px;
    font-weight: 700;
    letter-spacing: 3px;
    margin-bottom: 16px;
}}

/* ── Menu screen ── */
.menu-screen {{
    background: radial-gradient(ellipse at 50% 30%, #1a0b2e 0%, {COLORS['bg_primary']} 70%);
    min-height: 100vh;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 40px;
}}
.menu-title {{
    font-family: 'Kode Mono', 'Rajdhani', sans-serif;
    font-size: 56px;
    font-weight: 700;
    letter-spacing: 4px;
    background: linear-gradient(135deg, #c084fc, #22d3ee, #f59e0b);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    text-align: center;
    margin-bottom: 8px;
}}
.menu-subtitle {{
    font-family: 'Kode Mono', 'Rajdhani', sans-serif;
    font-size: 18px;
    letter-spacing: 3px;
    color: {COLORS['text_secondary']};
    text-align: center;
    margin-bottom: 40px;
}}

/* ── Inventory item ── */
.inv-item {{
    display: inline-flex;
    align-items: center;
    gap: 4px;
    background: {COLORS['bg_card']};
    border: 1px solid {COLORS['border']};
    border-radius: 6px;
    padding: 3px 8px;
    font-size: 12px;
    margin: 2px;
}}

/* ── Direction pad ── */
.dpad {{
    display: grid;
    grid-template-columns: repeat(3, 40px);
    grid-template-rows: repeat(3, 40px);
    gap: 3px;
    justify-content: center;
}}
.dpad-btn {{
    background: {COLORS['bg_card']};
    border: 1px solid {COLORS['border']};
    border-radius: 6px;
    color: {COLORS['text_primary']};
    font-size: 16px;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.1s;
    width: 40px;
    height: 40px;
}}
.dpad-btn:hover {{
    background: {COLORS['border']};
    border-color: {COLORS['accent_cyan']};
    color: {COLORS['accent_cyan']};
}}
.dpad-btn:active {{
    transform: scale(0.92);
    background: {COLORS['accent_cyan']}22;
}}
.dpad-center {{ opacity: 0; pointer-events: none; }}

/* ── Storm overlay ── */
.storm-banner {{
    background: linear-gradient(135deg, #3d1a1a, #6b2a2a);
    border: 1px solid {COLORS['accent_red']};
    border-radius: 8px;
    padding: 8px 14px;
    color: {COLORS['accent_red']};
    font-weight: 600;
    font-size: 13px;
    animation: storm-pulse 2s ease infinite;
    text-align: center;
}}
@keyframes storm-pulse {{
    0%, 100% {{ opacity: 1; }}
    50% {{ opacity: 0.7; }}
}}

/* ── Responsive layout ── */
.game-layout {{
    display: grid;
    grid-template-columns: 210px 1fr 220px;
    gap: 10px;
    padding: 10px;
    min-height: 100vh;
    align-items: start;
}}
@media (max-width: 900px) {{
    .game-layout {{
        grid-template-columns: 1fr;
    }}
}}

/* ── Paused overlay ── */
.paused-overlay {{
    position: absolute;
    inset: 0;
    background: rgba(0,0,0,0.65);
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-family: 'Kode Mono', 'Rajdhani', sans-serif;
    font-size: 32px;
    font-weight: 700;
    color: {COLORS['accent_amber']};
    letter-spacing: 4px;
    z-index: 20;
}}
"""

# ─────────────────────────────────────────────────────────────────────────────
# Terrain & Object Colors
# ─────────────────────────────────────────────────────────────────────────────

TERRAIN_STYLE: dict = {
    "grass": {
        "bg":     "linear-gradient(145deg, #0d2e1c 0%, #134e2c 60%, #0d3820 100%)",
        "border": "1px solid rgba(16, 185, 129, 0.25)",
        "color":  "#34d399",
        "shadow": "inset 0 0 6px rgba(16, 185, 129, 0.15)",
    },
    "water": {
        "bg":     "linear-gradient(145deg, #07223d 0%, #0c3e66 60%, #082946 100%)",
        "border": "1px solid rgba(34, 211, 238, 0.28)",
        "color":  "#38bdf8",
        "shadow": "inset 0 0 8px rgba(34, 211, 238, 0.22)",
    },
    "forest": {
        "bg":     "linear-gradient(145deg, #052415 0%, #083c22 60%, #062b18 100%)",
        "border": "1px solid rgba(5, 150, 105, 0.35)",
        "color":  "#10b981",
        "shadow": "inset 0 0 8px rgba(6, 78, 59, 0.35)",
    },
    "mountain": {
        "bg":     "linear-gradient(145deg, #1f1b30 0%, #30294e 60%, #221d37 100%)",
        "border": "1px solid rgba(168, 85, 247, 0.35)",
        "color":  "#c084fc",
        "shadow": "0 0 5px rgba(168, 85, 247, 0.18), inset 0 1px 2px rgba(255, 255, 255, 0.12)",
    },
    "sand": {
        "bg":     "linear-gradient(145deg, #30200d 0%, #4e3515 60%, #38250f 100%)",
        "border": "1px solid rgba(245, 158, 11, 0.28)",
        "color":  "#fbbf24",
        "shadow": "inset 0 0 6px rgba(245, 158, 11, 0.16)",
    },
    "mud": {
        "bg":     "linear-gradient(145deg, #271e11 0%, #3f2f1a 60%, #2b1f10 100%)",
        "border": "1px solid rgba(217, 119, 6, 0.28)",
        "color":  "#f59e0b",
        "shadow": "inset 0 0 8px rgba(180, 83, 9, 0.3)",
    },
    "path": {
        "bg":     "linear-gradient(145deg, #1d1730 0%, #2f2350 60%, #201938 100%)",
        "border": "1px solid rgba(192, 132, 252, 0.38)",
        "color":  "#e9d5ff",
        "shadow": "0 0 6px rgba(168, 85, 247, 0.22)",
    },
    "cliff": {
        "bg":     "linear-gradient(145deg, #181922 0%, #282c3b 60%, #1b1c26 100%)",
        "border": "1px solid rgba(148, 163, 184, 0.3)",
        "color":  "#94a3b8",
        "shadow": "inset 0 0 8px rgba(0, 0, 0, 0.6)",
    },
}

TERRAIN_BG: dict = {
    "grass":    "#103f24",
    "water":    "#0a3558",
    "forest":   "#072f1b",
    "mountain": "#2a2444",
    "sand":     "#442e13",
    "mud":      "#352613",
    "path":     "#292042",
    "cliff":    "#21232e",
}

OBJECT_GLOW: dict = {
    "supply_cache": "#f59e0b",
    "camp":         "#10b981",
    "cave":         "#8b949e",
    "water_source": "#22d3ee",
    "radio_beacon": "#a855f7",
    "rescue_point": "#10b981",
    "battery":      "#f59e0b",
    "medicine":     "#f78166",
    "injured_npc":  "#ec4899",
    "animal":       "#fbbf24",
}
