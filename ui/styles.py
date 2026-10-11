"""
CSS Styles and Cyberpunk Theme for Butterfly Effect: Island Survival.
Inspired by Manipal Hackathon 2026 (M#26 - hackathon.manipal.edu).
"""

import base64
from pathlib import Path

# ─────────────────────────────────────────────────────────────────────────────
# Design tokens — Manipal Hackathon 2026 (M#26) Palette
# ─────────────────────────────────────────────────────────────────────────────

COLORS = {
    "bg_primary":     "#050508",         # Deep void obsidian
    "bg_secondary":   "#090a10",         # Dark surface
    "bg_panel":       "rgba(13, 16, 29, 0.85)", # Cyberpunk glass panel
    "bg_card":        "rgba(19, 23, 38, 0.9)",  # Card surface
    "border":         "rgba(255, 255, 255, 0.1)", # Sleek subtle glass border
    "border_glow":    "rgba(168, 85, 247, 0.45)",# Purple neon glow
    "border_cyan":    "rgba(34, 211, 238, 0.4)", # Cyan neon border
    "text_primary":   "#ffffff",         # Pure white
    "text_secondary": "#94a3b8",         # Slate 400
    "text_muted":     "#64748b",         # Slate 500
    "accent_purple":  "#a855f7",         # M#26 Purple
    "accent_fuchsia": "#d946ef",         # M#26 Fuchsia
    "accent_cyan":    "#22d3ee",         # M#26 Cyber Cyan
    "accent_blue":    "#38bdf8",         # Electric Sky Blue
    "accent_indigo":  "#6366f1",         # Deep Indigo
    "accent_green":   "#10b981",         # Emerald health
    "accent_amber":   "#f59e0b",         # Warning amber
    "accent_red":     "#ef4444",         # Hazard / Storm red
    "health_green":   "#10b981",
    "energy_blue":    "#38bdf8",
    "hunger_amber":   "#f59e0b",
    "thirst_cyan":    "#22d3ee",
    "grid_line":      "rgba(255, 255, 255, 0.06)",
    "player_color":   "#22d3ee",         # Neon cyan player aura
    "hazard_color":   "#ef4444",         # Storm / hazard glow
    "path_color":     "#c084fc",         # Glowing purple A* path
}


def get_butterfly_logo_data_uri() -> str:
    """Load the official 3D butterfly image as a base64 data URI."""
    try:
        path = Path(__file__).parent / "about_us.webp"
        if path.exists():
            data = base64.b64encode(path.read_bytes()).decode("ascii")
            return f"data:image/webp;base64,{data}"
    except Exception:
        pass
    return ""


# ─────────────────────────────────────────────────────────────────────────────
# Global CSS injected into the page (M#26 Aesthetic)
# ─────────────────────────────────────────────────────────────────────────────

GLOBAL_CSS = f"""
@import url('https://fonts.googleapis.com/css2?family=Kode+Mono:wght@400;500;600;700&family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;600&display=swap');

*, *::before, *::after {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
}}

body, .v-application {{
    background: {COLORS['bg_primary']} !important;
    background-image: 
        radial-gradient(circle at 10% 15%, rgba(124, 58, 237, 0.22) 0%, transparent 45%),
        radial-gradient(circle at 90% 75%, rgba(34, 211, 238, 0.14) 0%, transparent 50%),
        linear-gradient(to right, rgba(255, 255, 255, 0.035) 1px, transparent 1px),
        linear-gradient(to bottom, rgba(255, 255, 255, 0.035) 1px, transparent 1px) !important;
    background-size: 100% 100%, 100% 100%, 3rem 3rem, 3rem 3rem !important;
    color: {COLORS['text_primary']} !important;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    min-height: 100vh;
}}

.font-kode {{
    font-family: 'Kode Mono', monospace !important;
}}

.font-mono-code {{
    font-family: 'JetBrains Mono', 'Courier New', monospace !important;
}}

/* ── Custom Scrollbar ── */
::-webkit-scrollbar {{ width: 6px; height: 6px; }}
::-webkit-scrollbar-track {{ background: rgba(5, 5, 8, 0.8); }}
::-webkit-scrollbar-thumb {{ background: rgba(168, 85, 247, 0.3); border-radius: 4px; }}
::-webkit-scrollbar-thumb:hover {{ background: rgba(168, 85, 247, 0.6); }}

/* ── Cyber HUD Boxes with Corner Reticles (Manipal Hackathon Style) ── */
.cyber-card {{
    position: relative;
    background: rgba(11, 14, 24, 0.85);
    border: 1px solid rgba(255, 255, 255, 0.1);
    backdrop-filter: blur(16px);
    border-radius: 12px;
    padding: 12px;
    transition: all 0.25s ease;
}}
.cyber-card:hover {{
    border-color: rgba(34, 211, 238, 0.4);
    box-shadow: 0 0 25px rgba(34, 211, 238, 0.15);
}}

.corner-tl {{
    position: absolute; top: -1px; left: -1px; width: 8px; height: 8px;
    border-top: 2px solid {COLORS['accent_cyan']}; border-left: 2px solid {COLORS['accent_cyan']};
    border-top-left-radius: 4px;
}}
.corner-tr {{
    position: absolute; top: -1px; right: -1px; width: 8px; height: 8px;
    border-top: 2px solid {COLORS['accent_cyan']}; border-right: 2px solid {COLORS['accent_cyan']};
    border-top-right-radius: 4px;
}}
.corner-bl {{
    position: absolute; bottom: -1px; left: -1px; width: 8px; height: 8px;
    border-bottom: 2px solid {COLORS['accent_cyan']}; border-left: 2px solid {COLORS['accent_cyan']};
    border-bottom-left-radius: 4px;
}}
.corner-br {{
    position: absolute; bottom: -1px; right: -1px; width: 8px; height: 8px;
    border-bottom: 2px solid {COLORS['accent_cyan']}; border-right: 2px solid {COLORS['accent_cyan']};
    border-bottom-right-radius: 4px;
}}

/* ── Purple Glow Corner Variants ── */
.corner-purple-tl {{ position: absolute; top: -1px; left: -1px; width: 8px; height: 8px; border-top: 2px solid {COLORS['accent_purple']}; border-left: 2px solid {COLORS['accent_purple']}; border-top-left-radius: 4px; }}
.corner-purple-tr {{ position: absolute; top: -1px; right: -1px; width: 8px; height: 8px; border-top: 2px solid {COLORS['accent_purple']}; border-right: 2px solid {COLORS['accent_purple']}; border-top-right-radius: 4px; }}
.corner-purple-bl {{ position: absolute; bottom: -1px; left: -1px; width: 8px; height: 8px; border-bottom: 2px solid {COLORS['accent_purple']}; border-left: 2px solid {COLORS['accent_purple']}; border-bottom-left-radius: 4px; }}
.corner-purple-br {{ position: absolute; bottom: -1px; right: -1px; width: 8px; height: 8px; border-bottom: 2px solid {COLORS['accent_purple']}; border-right: 2px solid {COLORS['accent_purple']}; border-bottom-right-radius: 4px; }}

/* ── Manipal Hackathon Marquee Ticker ── */
.marquee-container {{
    width: 100%;
    overflow: hidden;
    white-space: nowrap;
    border-top: 1px solid rgba(217, 70, 239, 0.25);
    border-bottom: 1px solid rgba(217, 70, 239, 0.25);
    background: linear-gradient(90deg, #1b0730 0%, #290945 50%, #1b0730 100%);
    padding: 7px 0;
}}
.marquee-content {{
    display: inline-flex;
    align-items: center;
    gap: 20px;
    animation: marquee-scroll 32s linear infinite;
}}
.marquee-container:hover .marquee-content {{
    animation-play-state: paused;
}}
@keyframes marquee-scroll {{
    0% {{ transform: translateX(0%); }}
    100% {{ transform: translateX(-50%); }}
}}

/* ── Floating Pill Navigation ── */
.nav-pill-wrapper {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 8px 18px;
    margin: 8px 14px 4px;
    border-radius: 9999px;
    background: rgba(6, 7, 12, 0.75);
    backdrop-filter: blur(18px);
    border: 1px solid rgba(255, 255, 255, 0.12);
    box-shadow: 0 4px 25px rgba(0, 0, 0, 0.4);
}}

/* ── Neon Buttons ── */
.btn-cyber-primary {{
    background: linear-gradient(135deg, #7c3aed 0%, #a855f7 50%, #4f46e5 100%) !important;
    border: 1px solid rgba(255, 255, 255, 0.25) !important;
    border-radius: 9999px !important;
    color: #ffffff !important;
    font-weight: 700 !important;
    font-family: 'Kode Mono', monospace !important;
    box-shadow: 0 0 20px rgba(168, 85, 247, 0.4) !important;
    transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1) !important;
    cursor: pointer !important;
}}
.btn-cyber-primary:hover {{
    transform: translateY(-1px) scale(1.02);
    box-shadow: 0 0 35px rgba(168, 85, 247, 0.75) !important;
}}

/* ── Grid Cells ── */
.grid-cell {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    border-radius: 3px;
    cursor: pointer;
    user-select: none;
    transition: transform 0.1s ease, filter 0.15s ease;
}}
.grid-cell:hover {{
    transform: scale(1.1);
    z-index: 10;
    filter: brightness(1.3);
}}
.grid-cell-player {{
    animation: player-aura 1.5s ease-in-out infinite alternate;
}}
@keyframes player-aura {{
    0% {{ box-shadow: 0 0 8px {COLORS['accent_cyan']}, 0 0 3px {COLORS['accent_cyan']}; }}
    100% {{ box-shadow: 0 0 18px {COLORS['accent_cyan']}, 0 0 6px {COLORS['accent_cyan']}; }}
}}

/* ── Animated Gradient Text ── */
.text-gradient-purple {{
    background: linear-gradient(135deg, #c084fc 0%, #e879f9 50%, #818cf8 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}}
.text-gradient-cyan {{
    background: linear-gradient(135deg, #ffffff 0%, #a5f3fc 50%, #38bdf8 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}}
"""

# ─────────────────────────────────────────────────────────────────────────────
# Terrain & Object Styling
# ─────────────────────────────────────────────────────────────────────────────

TERRAIN_BG: dict = {
    "grass":    "#0d2011",
    "water":    "#071529",
    "forest":   "#091708",
    "mountain": "#191924",
    "sand":     "#1f1d13",
    "mud":      "#171410",
    "path":     "#1b1713",
    "cliff":    "#111116",
}

OBJECT_GLOW: dict = {
    "supply_cache": "#f59e0b",
    "camp":         "#10b981",
    "cave":         "#94a3b8",
    "water_source": "#22d3ee",
    "radio_beacon": "#a855f7",
    "rescue_point": "#10b981",
    "battery":      "#f59e0b",
    "medicine":     "#f43f5e",
    "injured_npc":  "#ec4899",
    "animal":       "#fbbf24",
}
