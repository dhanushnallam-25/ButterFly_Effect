"""
Game Rules — difficulty configuration and rule constants.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Dict


@dataclass(frozen=True)
class DifficultyConfig:
    name: str
    label: str                  # display name
    health_start: int
    energy_start: int
    food_start: int
    water_start: int
    inventory_cap: int
    mission_turns: int
    hunger_interval: int        # turns between hunger tick
    thirst_interval: int        # turns between thirst tick
    energy_regen_rest: int      # energy restored when resting at camp
    hazard_damage: int          # damage on hazardous terrain
    energy_per_move_base: float # base energy per move (multiplied by terrain)
    consequence_delay_factor: float  # 1.0 = normal, 0.8 = faster consequences


DIFFICULTIES: Dict[str, DifficultyConfig] = {
    "easy": DifficultyConfig(
        name="easy",
        label="🌿 Easy",
        health_start=120,
        energy_start=120,
        food_start=5,
        water_start=5,
        inventory_cap=10,
        mission_turns=120,
        hunger_interval=12,
        thirst_interval=10,
        energy_regen_rest=30,
        hazard_damage=5,
        energy_per_move_base=0.7,
        consequence_delay_factor=1.2,
    ),
    "medium": DifficultyConfig(
        name="medium",
        label="🔥 Medium",
        health_start=100,
        energy_start=100,
        food_start=3,
        water_start=3,
        inventory_cap=8,
        mission_turns=90,
        hunger_interval=8,
        thirst_interval=6,
        energy_regen_rest=20,
        hazard_damage=10,
        energy_per_move_base=1.0,
        consequence_delay_factor=1.0,
    ),
    "hard": DifficultyConfig(
        name="hard",
        label="💀 Hard",
        health_start=80,
        energy_start=80,
        food_start=2,
        water_start=2,
        inventory_cap=6,
        mission_turns=70,
        hunger_interval=5,
        thirst_interval=4,
        energy_regen_rest=12,
        hazard_damage=15,
        energy_per_move_base=1.3,
        consequence_delay_factor=0.8,
    ),
}


def get_difficulty(name: str) -> DifficultyConfig:
    name = name.lower()
    if name not in DIFFICULTIES:
        raise ValueError(f"Unknown difficulty: {name!r}")
    return DIFFICULTIES[name]


# ─────────────────────────────────────────────────────────────────────────────
# Mission stage constants
# ─────────────────────────────────────────────────────────────────────────────

class MissionStage:
    EXPLORE         = "explore"
    FIND_CAMP       = "find_camp"
    COLLECT_BATTERY = "collect_battery"
    REPAIR_BEACON   = "repair_beacon"
    ACTIVATE_BEACON = "activate_beacon"
    RESCUED         = "rescued"


STAGE_LABELS: Dict[str, str] = {
    MissionStage.EXPLORE:         "🗺️ Explore the island",
    MissionStage.FIND_CAMP:       "⛺ Find the abandoned camp",
    MissionStage.COLLECT_BATTERY: "🔋 Find a battery for the beacon",
    MissionStage.REPAIR_BEACON:   "🔧 Repair the radio beacon",
    MissionStage.ACTIVATE_BEACON: "📡 Activate the rescue beacon",
    MissionStage.RESCUED:         "🚁 Rescue incoming!",
}


# ─────────────────────────────────────────────────────────────────────────────
# Item identifiers used in inventory
# ─────────────────────────────────────────────────────────────────────────────

class Item:
    WOOD     = "wood"
    MEDICINE = "medicine"
    BATTERY  = "battery"
    MAP      = "map"
    FOOD     = "food"
    WATER    = "water_bottle"


# Inventory weight (in slots) of each item
ITEM_WEIGHT: Dict[str, int] = {
    Item.WOOD:     1,
    Item.MEDICINE: 1,
    Item.BATTERY:  1,
    Item.MAP:      0,   # map occupies no slot
    Item.FOOD:     1,
    Item.WATER:    1,
}
