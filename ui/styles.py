"""
CSS Styles for Butterfly Effect: Island Survival.

All style strings are inlined here to avoid external file dependencies.
"""

# ─────────────────────────────────────────────────────────────────────────────
# Design tokens
# ─────────────────────────────────────────────────────────────────────────────

COLORS = {
    "bg_primary":    "#0d1117",
    "bg_secondary":  "#161b22",
    "bg_panel":      "#1c2333",
    "bg_card":       "#21262d",
    "border":        "#30363d",
    "text_primary":  "#e6edf3",
    "text_secondary":"#8b949e",
    "accent_green":  "#3fb950",
    "accent_amber":  "#d29922",
    "accent_cyan":   "#58a6ff",
    "accent_red":    "#f85149",
    "accent_purple": "#bc8cff",
    "health_green":  "#3fb950",
    "energy_blue":   "#58a6ff",
    "hunger_amber":  "#d29922",
    "thirst_cyan":   "#39c5cf",
    "grid_line":     "#21262d",
    "player_color":  "#ffd700",
    "hazard_color":  "#f85149",
    "path_color":    "#58a6ff",
}


# ─────────────────────────────────────────────────────────────────────────────
# Global CSS injected into the page
# ─────────────────────────────────────────────────────────────────────────────

GLOBAL_CSS = f"""
@import url('https://fonts.googleapis.com/css2?family=Rajdhani:wght@400;600;700&family=Share+Tech+Mono&family=Inter:wght@400;500;600&display=swap');

*, *::before, *::after {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
}}

body, .v-application {{
    background: {COLORS['bg_primary']} !important;
    color: {COLORS['text_primary']} !important;
    font-family: 'Inter', sans-serif;
}}

/* ── Scrollbar ── */
::-webkit-scrollbar {{ width: 6px; height: 6px; }}
::-webkit-scrollbar-track {{ background: {COLORS['bg_secondary']}; }}
::-webkit-scrollbar-thumb {{ background: {COLORS['border']}; border-radius: 3px; }}

/* ── Panels ── */
.game-panel {{
    background: {COLORS['bg_panel']};
    border: 1px solid {COLORS['border']};
    border-radius: 10px;
    padding: 12px;
    margin-bottom: 8px;
}}

.game-panel-title {{
    font-family: 'Rajdhani', sans-serif;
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
    font-family: 'Share Tech Mono', monospace;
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
.grid-cell.player-cell {{
    box-shadow: 0 0 10px {COLORS['player_color']}, 0 0 4px {COLORS['player_color']};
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
    filter: brightness(0.3) saturate(0.5);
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
    background: linear-gradient(135deg, #1f6feb, #388bfd);
    border-color: #388bfd;
    color: #fff;
    font-weight: 600;
}}
.game-btn.danger {{
    background: linear-gradient(135deg, #8b0000, #f85149);
    border-color: #f85149;
    color: #fff;
}}
.game-btn.success {{
    background: linear-gradient(135deg, #1a4731, #3fb950);
    border-color: #3fb950;
    color: #fff;
}}

/* ── Event log ── */
.event-log {{
    max-height: 160px;
    overflow-y: auto;
    padding: 6px;
    font-family: 'Share Tech Mono', monospace;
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
    border: 1px solid #3fb95066;
    border-radius: 8px;
    padding: 8px 12px;
    font-family: 'Rajdhani', sans-serif;
    font-size: 15px;
    font-weight: 600;
    color: {COLORS['accent_green']};
    letter-spacing: 0.5px;
}}

/* ── Timer ── */
.timer-display {{
    font-family: 'Share Tech Mono', monospace;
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
    font-family: 'Rajdhani', sans-serif;
    font-size: 48px;
    font-weight: 700;
    letter-spacing: 3px;
    margin-bottom: 16px;
}}

/* ── Menu screen ── */
.menu-screen {{
    background: radial-gradient(ellipse at 50% 30%, #0d2a1e 0%, #0d1117 70%);
    min-height: 100vh;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 40px;
}}
.menu-title {{
    font-family: 'Rajdhani', sans-serif;
    font-size: 56px;
    font-weight: 700;
    letter-spacing: 4px;
    background: linear-gradient(135deg, #3fb950, #58a6ff, #d29922);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    text-align: center;
    margin-bottom: 8px;
}}
.menu-subtitle {{
    font-family: 'Rajdhani', sans-serif;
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
    grid-template-columns: 220px 1fr 220px;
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
    font-family: 'Rajdhani', sans-serif;
    font-size: 32px;
    font-weight: 700;
    color: {COLORS['accent_amber']};
    letter-spacing: 4px;
    z-index: 20;
}}
"""

# ─────────────────────────────────────────────────────────────────────────────
# Terrain-specific CSS colours (background-color per terrain type)
# ─────────────────────────────────────────────────────────────────────────────

TERRAIN_BG: dict = {
    "grass":    "#1a2e0e",
    "water":    "#0a1f3a",
    "forest":   "#0d1f08",
    "mountain": "#2a2520",
    "sand":     "#2e2617",
    "mud":      "#221b0f",
    "path":     "#261f12",
    "cliff":    "#151210",
}

OBJECT_GLOW: dict = {
    "supply_cache": "#d29922",
    "camp":         "#3fb950",
    "cave":         "#8b949e",
    "water_source": "#39c5cf",
    "radio_beacon": "#58a6ff",
    "rescue_point": "#3fb950",
    "battery":      "#d29922",
    "medicine":     "#f78166",
    "injured_npc":  "#ffa500",
    "animal":       "#e8c57d",
}
