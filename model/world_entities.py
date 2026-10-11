"""
World entities — terrain constants, cell types, and static island layouts.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, Any, Optional, List, Tuple

# ─────────────────────────────────────────────────────────────────────────────
# Terrain / Cell Type Constants
# ─────────────────────────────────────────────────────────────────────────────

class Terrain:
    GRASS      = "grass"
    WATER      = "water"
    FOREST     = "forest"
    MOUNTAIN   = "mountain"
    SAND       = "sand"
    MUD        = "mud"
    PATH       = "path"
    CLIFF      = "cliff"

# ─────────────────────────────────────────────────────────────────────────────
# Object Types
# ─────────────────────────────────────────────────────────────────────────────

class ObjType:
    TREE          = "tree"
    ROCK          = "rock"
    SUPPLY_CACHE  = "supply_cache"
    CAMP          = "camp"
    CAVE          = "cave"
    WATER_SOURCE  = "water_source"
    RADIO_BEACON  = "radio_beacon"
    BATTERY       = "battery"
    MEDICINE      = "medicine"
    FOOD_ITEM     = "food_item"
    WOOD_PILE     = "wood_pile"
    MAP_FRAGMENT  = "map_fragment"
    INJURED_NPC   = "injured_npc"
    ANIMAL        = "animal"
    RESCUE_POINT  = "rescue_point"
    HAZARD        = "hazard"
    STORM_DAMAGE  = "storm_damage"

# walkability per terrain
WALKABLE_TERRAIN = {
    Terrain.GRASS:    True,
    Terrain.WATER:    False,
    Terrain.FOREST:   True,
    Terrain.MOUNTAIN: False,
    Terrain.SAND:     True,
    Terrain.MUD:      True,
    Terrain.PATH:     True,
    Terrain.CLIFF:    False,
}

# extra energy cost per terrain
TERRAIN_ENERGY_COST: Dict[str, float] = {
    Terrain.GRASS:    1.0,
    Terrain.FOREST:   2.0,
    Terrain.SAND:     1.5,
    Terrain.MUD:      2.5,
    Terrain.PATH:     0.5,
}

# visual symbol for each terrain
TERRAIN_SYMBOL: Dict[str, str] = {
    Terrain.GRASS:    "·",
    Terrain.WATER:    "≈",
    Terrain.FOREST:   "♣",
    Terrain.MOUNTAIN: "▲",
    Terrain.SAND:     "░",
    Terrain.MUD:      "~",
    Terrain.PATH:     "─",
    Terrain.CLIFF:    "█",
}

TERRAIN_CSS: Dict[str, str] = {
    Terrain.GRASS:    "#2d4a1e",
    Terrain.WATER:    "#1a3a5c",
    Terrain.FOREST:   "#1a3010",
    Terrain.MOUNTAIN: "#3a3530",
    Terrain.SAND:     "#4a3f28",
    Terrain.MUD:      "#3a2e1a",
    Terrain.PATH:     "#3d3520",
    Terrain.CLIFF:    "#252220",
}

OBJECT_SYMBOL: Dict[str, str] = {
    ObjType.TREE:         "🌲",
    ObjType.ROCK:         "🪨",
    ObjType.SUPPLY_CACHE: "📦",
    ObjType.CAMP:         "⛺",
    ObjType.CAVE:         "🕳️",
    ObjType.WATER_SOURCE: "💧",
    ObjType.RADIO_BEACON: "📡",
    ObjType.BATTERY:      "🔋",
    ObjType.MEDICINE:     "💊",
    ObjType.FOOD_ITEM:    "🍖",
    ObjType.WOOD_PILE:    "🪵",
    ObjType.MAP_FRAGMENT: "🗺️",
    ObjType.INJURED_NPC:  "🤕",
    ObjType.ANIMAL:       "🦊",
    ObjType.RESCUE_POINT: "🚁",
    ObjType.HAZARD:       "⚠️",
    ObjType.STORM_DAMAGE: "💨",
}

# ─────────────────────────────────────────────────────────────────────────────
# WorldObject — interactive entity on the grid
# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class WorldObject:
    obj_id: str
    obj_type: str
    x: int
    y: int
    name: str
    description: str
    collectible: bool = False
    interactable: bool = True
    collected: bool = False
    active: bool = True
    state: Dict[str, Any] = field(default_factory=dict)

    # payloads when collected
    gives_food: int = 0
    gives_water: int = 0
    gives_wood: int = 0
    gives_medicine: int = 0
    gives_battery: int = 0
    gives_map: bool = False
    restores_energy: int = 0
    restores_health: int = 0

    # consequence metadata
    consequence_id: Optional[str] = None
    consequence_description: Optional[str] = None

    @property
    def symbol(self) -> str:
        return OBJECT_SYMBOL.get(self.obj_type, "?")

    def __repr__(self) -> str:
        return f"WorldObject({self.obj_type} @ ({self.x},{self.y}) active={self.active})"


# ─────────────────────────────────────────────────────────────────────────────
# Island Layout Definition
# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class IslandLayout:
    """
    A fully specified island layout.

    Grid origin is bottom-left: x increases right, y increases up.
    """
    layout_id: str
    name: str
    description: str
    width: int
    height: int

    # 2-D list[y][x] of Terrain constants
    terrain: List[List[str]]

    # initial world objects
    objects: List[WorldObject]

    # player start position
    player_start: Tuple[int, int]

    # radio beacon position (main mission target)
    radio_beacon_pos: Tuple[int, int]

    # wildlife spawns: list of (x, y, patrol_range)
    wildlife_spawns: List[Tuple[int, int, int]] = field(default_factory=list)


# ─────────────────────────────────────────────────────────────────────────────
# Helper — build terrain grid from ASCII art
# ─────────────────────────────────────────────────────────────────────────────

def _terrain_from_ascii(rows: List[str]) -> List[List[str]]:
    """
    Convert an ASCII art list (top-row first) to a terrain grid [y][x]
    where y=0 is the bottom row.

    Legend:
      '.' = GRASS
      '~' = WATER
      'T' = FOREST
      '^' = MOUNTAIN
      's' = SAND
      'm' = MUD
      '-' = PATH
      '#' = CLIFF
    """
    mapping = {
        ".": Terrain.GRASS,
        "~": Terrain.WATER,
        "T": Terrain.FOREST,
        "^": Terrain.MOUNTAIN,
        "s": Terrain.SAND,
        "m": Terrain.MUD,
        "-": Terrain.PATH,
        "#": Terrain.CLIFF,
    }
    result = []
    for row in reversed(rows):          # flip so y=0 is bottom
        result.append([mapping.get(ch, Terrain.GRASS) for ch in row])
    return result


# ─────────────────────────────────────────────────────────────────────────────
# Layout 1: "Jungle Shore"
# ─────────────────────────────────────────────────────────────────────────────

def _make_layout_1() -> IslandLayout:
    ascii_rows = [
        "~~~~~~~~~~~~~~~~~~~~",    # y=19 (top of grid = row 0 in display)
        "~~~TTTTT^^^^TTTT~~~",
        "~~TT.....^^..TTT~~~",
        "~~T.......^...TT~~~",
        "~~T..TTT..^....T~~~",
        "~sT..T.T...s...T~~~",
        "~ss...T....s..TT~~~",
        "~ss..---...ss.TT~~~",
        "~s...---...ssTTT~~~",
        "~ss..---...sssT~~~~",
        "~sss.mmm...ssss~~~~",
        "~ssss.mm....sss~~~~",
        "~ssss.mm....sss~~~~",
        "~ssss.......sss~~~~",
        "~ssss...sss.sss~~~~",
        "~ssss..ssss.sss~~~~",
        "~ssss..ssss.sss~~~~",
        "~ssssssssssssss~~~~",
        "~ssssssssssssss~~~~",
        "~~~~~~~~~~~~~~~~~~~~",    # y=0 (bottom)
    ]
    # Pad all rows to width 20
    rows = [r.ljust(20, "~") for r in ascii_rows]
    terrain = _terrain_from_ascii(rows)

    objects = [
        WorldObject("tree_1",   ObjType.TREE,         3,  14, "Old Oak",         "A large tree. Provides wood if cut.", collectible=False, interactable=True, consequence_id="tree_cut_1", consequence_description="Cutting this tree removes shelter near the eastern clearing.", gives_wood=2),
        WorldObject("tree_2",   ObjType.TREE,         5,  13, "Pine Tree",       "A tall pine.", collectible=False, interactable=True, gives_wood=1),
        WorldObject("rock_1",   ObjType.ROCK,         9,  11, "Boulder",         "Impassable rock formation.", collectible=False, interactable=False),
        WorldObject("camp_1",   ObjType.CAMP,         7,  12, "Abandoned Camp",  "An old campsite. May hold supplies.", interactable=True, restores_energy=15),
        WorldObject("cache_1",  ObjType.SUPPLY_CACHE, 4,   9, "Supply Cache A",  "A sealed cache. Contains useful items.", collectible=True, gives_food=2, gives_water=1),
        WorldObject("water_1",  ObjType.WATER_SOURCE, 12,  7, "Fresh Spring",    "Clean drinking water.", collectible=True, gives_water=3),
        WorldObject("cave_1",   ObjType.CAVE,         15, 15, "Dark Cave",       "A cave. Might hold valuable items.", interactable=True),
        WorldObject("battery_1",ObjType.BATTERY,      15, 15, "Battery",         "A battery for the radio beacon.", collectible=True, gives_battery=1, state={"hidden_in_cave": True}),
        WorldObject("med_1",    ObjType.MEDICINE,     6,  10, "Medicine Kit",    "First aid kit.", collectible=True, gives_medicine=1, restores_health=20),
        WorldObject("food_1",   ObjType.FOOD_ITEM,    10, 13, "Ration Pack",     "Emergency food ration.", collectible=True, gives_food=1),
        WorldObject("map_1",    ObjType.MAP_FRAGMENT, 7,  12, "Island Map",      "A partial map of the island.", collectible=True, gives_map=True),
        WorldObject("npc_1",    ObjType.INJURED_NPC,  11, 12, "Injured Explorer","An explorer in need of help.", interactable=True),
        WorldObject("wood_1",   ObjType.WOOD_PILE,    8,  14, "Wood Pile",       "Pre-cut timber.", collectible=True, gives_wood=3),
        WorldObject("beacon_1", ObjType.RADIO_BEACON, 16, 16, "Radio Beacon",    "The rescue radio. Needs a battery.", interactable=True),
        WorldObject("rescue_1", ObjType.RESCUE_POINT, 16, 17, "Rescue Point",    "Helicopter landing zone.", interactable=True),
        WorldObject("animal_1", ObjType.ANIMAL,       14, 11, "Fox",             "A wary fox. Disturbing it may have consequences.", interactable=True, consequence_id="animal_disturbed", consequence_description="Disturbing the fox may cause it to scatter animals in the area later."),
    ]

    return IslandLayout(
        layout_id="jungle_shore",
        name="Jungle Shore",
        description="A lush jungle island with a sandy shore and a hidden cave.",
        width=20, height=20,
        terrain=terrain,
        objects=objects,
        player_start=(3, 3),
        radio_beacon_pos=(16, 16),
        wildlife_spawns=[(14, 11, 3), (12, 9, 2)],
    )


# ─────────────────────────────────────────────────────────────────────────────
# Layout 2: "Rocky Highlands"
# ─────────────────────────────────────────────────────────────────────────────

def _make_layout_2() -> IslandLayout:
    ascii_rows = [
        "~~~~~~~~~~~~~~~~~~~~",
        "~~~^^^^^^^^^^^~~~~~~",
        "~~^^...........^~~~~",
        "~~^..TTTTTTT....^~~~",
        "~~^..T.....T.....~~~",
        "~~...T.---..T....~~~",
        "~~...T.---..T.s..~~~",
        "~~....T----..ssss~~~",
        "~~.....----..ssss~~~",
        "~~......---..sss.~~~",
        "~~...mm.......ss.~~~",
        "~~...mm.T....T...~~~",
        "~~...mm.TT..TT...~~~",
        "~~.......TTTT....~~~",
        "~~..^.....^......~~~",
        "~~........^^.....~~~",
        "~~........^^..s..~~~",
        "~~~~^^....^^.ss..~~~",
        "~~~~~^^^^^ss.~~~~~~~",
        "~~~~~~~~~~~~~~~~~~~~",
    ]
    rows = [r.ljust(20, "~") for r in ascii_rows]
    terrain = _terrain_from_ascii(rows)

    objects = [
        WorldObject("tree_A",   ObjType.TREE,         4,  14, "Jungle Tree A",  "Dense foliage.", collectible=False, interactable=True, gives_wood=2, consequence_id="tree_cut_A", consequence_description="Removing this tree exposes the muddy path to storms."),
        WorldObject("tree_B",   ObjType.TREE,         5,  12, "Jungle Tree B",  "A tall hardwood.", collectible=False, interactable=True, gives_wood=1),
        WorldObject("camp_A",   ObjType.CAMP,         5,  13, "Highland Camp",  "A reinforced campsite.", interactable=True, restores_energy=20),
        WorldObject("cache_A",  ObjType.SUPPLY_CACHE, 9,  12, "Crate A",        "Sealed supply crate.", collectible=True, gives_food=3, gives_water=1),
        WorldObject("water_A",  ObjType.WATER_SOURCE, 15,  7, "Rain Pool",      "Collected rainwater.", collectible=True, gives_water=2),
        WorldObject("cave_A",   ObjType.CAVE,         3,  16, "Highland Cave",  "Cold, dark passage.", interactable=True),
        WorldObject("battery_A",ObjType.BATTERY,       3,  16, "Battery Pack",   "Powers the beacon.", collectible=True, gives_battery=1, state={"hidden_in_cave": True}),
        WorldObject("med_A",    ObjType.MEDICINE,     10, 11, "Med Pack",       "Bandages and antiseptic.", collectible=True, gives_medicine=1, restores_health=20),
        WorldObject("food_A",   ObjType.FOOD_ITEM,    14, 13, "Fruit Stash",    "Wild fruit supply.", collectible=True, gives_food=2),
        WorldObject("map_A",    ObjType.MAP_FRAGMENT, 5,  13, "Camp Map",       "A map found at camp.", collectible=True, gives_map=True),
        WorldObject("npc_A",    ObjType.INJURED_NPC,  12, 14, "Lost Hiker",     "Needs assistance.", interactable=True),
        WorldObject("wood_A",   ObjType.WOOD_PILE,    7,  15, "Timber Stack",   "Pre-chopped logs.", collectible=True, gives_wood=2),
        WorldObject("beacon_A", ObjType.RADIO_BEACON, 16, 17, "Beacon Tower",   "Needs battery.", interactable=True),
        WorldObject("rescue_A", ObjType.RESCUE_POINT, 17, 17, "LZ Alpha",       "Rescue landing zone.", interactable=True),
        WorldObject("animal_A", ObjType.ANIMAL,       8,  16, "Wild Boar",      "Aggressive if cornered.", interactable=True, consequence_id="boar_disturbed", consequence_description="Angering the boar may block the muddy path later."),
    ]

    return IslandLayout(
        layout_id="rocky_highlands",
        name="Rocky Highlands",
        description="Rugged highland terrain with caves, muddy passes, and dense jungle patches.",
        width=20, height=20,
        terrain=terrain,
        objects=objects,
        player_start=(4, 4),
        radio_beacon_pos=(16, 17),
        wildlife_spawns=[(8, 16, 2), (11, 13, 3)],
    )


# ─────────────────────────────────────────────────────────────────────────────
# Layout 3: "Delta Marshlands"
# ─────────────────────────────────────────────────────────────────────────────

def _make_layout_3() -> IslandLayout:
    ascii_rows = [
        "~~~~~~~~~~~~~~~~~~~~",
        "~~TTTT.....TTTTT~~~~",
        "~~T....---....TT~~~~",
        "~~T....---....TT~~~~",
        "~~TT...---..TTTT~~~~",
        "~~~T.........T~~~~~~",
        "~~~T.mmmmm...T~~~~~~",
        "~~~T.mmmmm...T~~~~~~",
        "~~~..mmmmm.......~~~",
        "~~~..mmmmm.......~~~",
        "~~~ss.mmm...ss...~~~",
        "~~~ss.......ss...~~~",
        "~~~~ss.....ss~~~~",
        "~~~~sss...sss~~~~",
        "~~~~~sssssss~~~~~",
        "~~~~~...sss.~~~~~",
        "~~~~~...sss.~~~~~",
        "~~~~~~..---..~~~~",
        "~~~~~~..---..~~~~",
        "~~~~~~~~~~~~~~~~~~~~",
    ]
    rows = [r.ljust(20, "~") for r in ascii_rows]
    terrain = _terrain_from_ascii(rows)

    objects = [
        WorldObject("tree_D1",  ObjType.TREE,         3,  16, "Marsh Tree 1",   "Old tree by the water.", collectible=False, interactable=True, gives_wood=2, consequence_id="tree_cut_D", consequence_description="Removing this tree floods the northern path during storms."),
        WorldObject("tree_D2",  ObjType.TREE,         4,  14, "Marsh Tree 2",   "Dense undergrowth.", collectible=False, interactable=True, gives_wood=1),
        WorldObject("camp_D",   ObjType.CAMP,         9,  14, "Marsh Camp",     "A damp but functional camp.", interactable=True, restores_energy=15),
        WorldObject("cache_D",  ObjType.SUPPLY_CACHE, 14, 16, "Floating Crate", "Supplies in a sealed box.", collectible=True, gives_food=2, gives_water=2),
        WorldObject("water_D",  ObjType.WATER_SOURCE, 7,  10, "Marsh Spring",   "Muddy but drinkable.", collectible=True, gives_water=2),
        WorldObject("cave_D",   ObjType.CAVE,         15, 17, "Coastal Cave",   "A sea cave at low tide.", interactable=True),
        WorldObject("battery_D",ObjType.BATTERY,      15, 17, "Signal Battery", "Radio battery.", collectible=True, gives_battery=1, state={"hidden_in_cave": True}),
        WorldObject("med_D",    ObjType.MEDICINE,     9,  11, "Medical Bag",    "Stocked first aid.", collectible=True, gives_medicine=1, restores_health=20),
        WorldObject("food_D",   ObjType.FOOD_ITEM,    12, 12, "Smoked Fish",    "Preserved food.", collectible=True, gives_food=2),
        WorldObject("map_D",    ObjType.MAP_FRAGMENT, 9,  14, "Marsh Map",      "Shows safe paths through the marsh.", collectible=True, gives_map=True),
        WorldObject("npc_D",    ObjType.INJURED_NPC,  13, 13, "Stranded Sailor","Needs medicine.", interactable=True),
        WorldObject("wood_D",   ObjType.WOOD_PILE,    6,  13, "Driftwood",      "Dry wood pile.", collectible=True, gives_wood=2),
        WorldObject("beacon_D", ObjType.RADIO_BEACON, 17, 12, "Coastal Beacon", "Rescue transmitter.", interactable=True),
        WorldObject("rescue_D", ObjType.RESCUE_POINT, 17, 11, "Coastal LZ",     "Helicopter pad.", interactable=True),
        WorldObject("animal_D", ObjType.ANIMAL,       8,  12, "Heron",          "A marsh bird.", interactable=True, consequence_id="heron_disturbed", consequence_description="Disturbing the heron reveals a hidden muddy path — or blocks it."),
    ]

    return IslandLayout(
        layout_id="delta_marshlands",
        name="Delta Marshlands",
        description="A maze of muddy waterways, mangroves, and coastal paths.",
        width=20, height=20,
        terrain=terrain,
        objects=objects,
        player_start=(3, 18),
        radio_beacon_pos=(17, 12),
        wildlife_spawns=[(8, 12, 3)],
    )


# ─────────────────────────────────────────────────────────────────────────────
# Registry
# ─────────────────────────────────────────────────────────────────────────────

LAYOUTS: Dict[str, IslandLayout] = {
    "jungle_shore":      _make_layout_1(),
    "rocky_highlands":   _make_layout_2(),
    "delta_marshlands":  _make_layout_3(),
}


def get_layout(layout_id: str) -> IslandLayout:
    if layout_id not in LAYOUTS:
        raise ValueError(f"Unknown layout: {layout_id!r}")
    return LAYOUTS[layout_id]


def get_all_layout_ids() -> List[str]:
    return list(LAYOUTS.keys())
