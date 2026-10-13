"""
IslandModel — the Mesa Model that is the single authoritative source of world state.
"""
from __future__ import annotations
import copy
import random
from typing import Any, Dict, List, Optional, Set, Tuple

try:
    from mesa import Model
    from mesa.space import SingleGrid
    MESA_OK = True
except ImportError:
    # Minimal stubs for unit tests
    class Model:                           # type: ignore
        def __init__(self): pass
    class SingleGrid:                      # type: ignore
        def __init__(self, w, h, torus): pass
    MESA_OK = False

from game.game_rules import DifficultyConfig, get_difficulty, MissionStage, STAGE_LABELS, Item
from game.consequence_engine import ConsequenceEngine
from model.agents import PlayerAgent, WildlifeAgent
from model.world_entities import (
    IslandLayout, WorldObject, ObjType, Terrain,
    WALKABLE_TERRAIN, TERRAIN_ENERGY_COST, get_layout
)


class IslandModel(Model):
    """
    Mesa model for the island survival game.

    Responsibilities
    ----------------
    - Maintains terrain grid, objects, and agent positions.
    - Runs one game turn per step() call.
    - Exposes query helpers used by the GameController and UI.
    """

    # ------------------------------------------------------------------ #
    # Construction                                                         #
    # ------------------------------------------------------------------ #

    def __init__(self, layout_id: str, difficulty: str = "medium", seed: int = 42):
        super().__init__()
        random.seed(seed)
        self.seed = seed
        self.layout_id = layout_id
        self.difficulty_name = difficulty
        self.cfg: DifficultyConfig = get_difficulty(difficulty)
        self.layout: IslandLayout = get_layout(layout_id)

        self.width  = self.layout.width
        self.height = self.layout.height

        # Mesa grid (used for agent placement)
        self._grid = SingleGrid(self.width, self.height, torus=False)

        # Terrain: indexed [y][x]
        self.terrain: List[List[str]] = copy.deepcopy(self.layout.terrain)

        # World objects: keyed by obj_id
        self.objects: Dict[str, WorldObject] = {
            o.obj_id: copy.deepcopy(o) for o in self.layout.objects
        }

        # Hazard cells: set of (x,y)
        self.hazard_cells: Set[Tuple[int, int]] = set()

        # Explored cells
        self.explored: Set[Tuple[int, int]] = set()

        # Suggested A* path (list of (x,y))
        self.astar_path: List[Tuple[int, int]] = []

        # Turn counter
        self.turn: int = 0
        self.turns_remaining: int = self.cfg.mission_turns

        # Game state
        self.state: str = "playing"   # "playing" | "victory" | "defeat" | "paused"
        self.defeat_reason: str = ""

        # Mission
        self.mission_stage: str = MissionStage.EXPLORE
        self.visited_camp: bool = False
        self.side_objectives_done: Set[str] = set()

        # Consequence engine
        self.consequences = ConsequenceEngine()

        # Weather / environment
        self.storm_active: bool = False
        self.storm_turns_remaining: int = 0

        # Stats for end screen
        self.stats: Dict[str, Any] = {
            "resources_collected": 0,
            "cells_explored":      0,
            "side_objectives":     0,
            "damage_taken":        0,
            "turns_used":          0,
        }

        # Create player agent
        sx, sy = self.layout.player_start
        self.player = PlayerAgent(
            unique_id=0,
            model=self,
            start=(sx, sy),
            cfg=self.cfg,
        )
        self._place_agent(self.player, sx, sy)
        self._mark_explored(sx, sy)

        # Create wildlife agents
        self.wildlife: List[WildlifeAgent] = []
        for i, (wx, wy, pr) in enumerate(self.layout.wildlife_spawns):
            wa = WildlifeAgent(
                unique_id=100 + i,
                model=self,
                x=wx, y=wy,
                patrol_range=pr,
                name=f"Wildlife-{i+1}",
            )
            self.wildlife.append(wa)

        # Resolve battery location: some batteries are "hidden in cave"
        self._battery_in_cave: Optional[str] = None
        for obj in self.objects.values():
            if obj.obj_type == ObjType.BATTERY and obj.state.get("hidden_in_cave"):
                self._battery_in_cave = obj.obj_id
                obj.active = False  # hidden until cave is explored

        # Resolve NPC helper reward: will be populated if player helps npc
        self._npc_helped: bool = False
        self._npc_reward_scheduled: bool = False

    # ------------------------------------------------------------------ #
    # Mesa step                                                            #
    # ------------------------------------------------------------------ #

    def step(self):
        if self.state not in ("playing",):
            return

        self.turn += 1
        self.turns_remaining = max(0, self.turns_remaining - 1)
        self.stats["turns_used"] = self.turn

        # --- passive player step (hunger, thirst) ---
        self.player.step()

        # --- wildlife step ---
        for wa in self.wildlife:
            if wa.state != WildlifeAgent.GONE:
                wa.step()

        # --- storm tick ---
        if self.storm_active:
            self.storm_turns_remaining -= 1
            if self.storm_turns_remaining <= 0:
                self.storm_active = False
                self._clear_storm_hazards()
                self.player.messages.append("🌤️ The storm has passed.")

        # --- consequence engine tick ---
        fired_events = self.consequences.tick(self.turn, self)
        for event in fired_events:
            self._apply_consequence(event)

        # --- check time limit ---
        if self.turns_remaining <= 0 and self.state == "playing":
            self._defeat("⏰ Time ran out before rescue arrived.")
            return

        # --- check health & survival stats ---
        if not self.player.is_alive():
            cause = self.player.death_cause()
            self._defeat(cause)
            return

        # --- mission stage advances ---
        self._check_mission_progress()

        # --- auto-explore adjacent ---
        self._mark_explored(self.player.x, self.player.y)

    # ------------------------------------------------------------------ #
    # Grid / terrain helpers                                              #
    # ------------------------------------------------------------------ #

    def get_terrain(self, x: int, y: int) -> str:
        if not self._in_bounds(x, y):
            return Terrain.CLIFF
        return self.terrain[y][x]

    def set_terrain(self, x: int, y: int, terrain_type: str):
        if self._in_bounds(x, y):
            self.terrain[y][x] = terrain_type

    def is_walkable(self, x: int, y: int) -> bool:
        if not self._in_bounds(x, y):
            return False
        terrain = self.terrain[y][x]
        if not WALKABLE_TERRAIN.get(terrain, False):
            return False
        if self.has_blocking_object(x, y):
            return False
        return True

    def has_blocking_object(self, x: int, y: int) -> bool:
        for obj in self.objects.values():
            if obj.x == x and obj.y == y and obj.active and not obj.collected:
                if obj.obj_type in (ObjType.ROCK,):
                    return True
                if obj.obj_type == ObjType.TREE and not obj.collectible:
                    return False   # trees are passable (slow, but passable)
        return False

    def has_hazard(self, x: int, y: int) -> bool:
        return (x, y) in self.hazard_cells

    def add_hazard(self, x: int, y: int):
        self.hazard_cells.add((x, y))

    def remove_hazard(self, x: int, y: int):
        self.hazard_cells.discard((x, y))

    def _in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.width and 0 <= y < self.height

    # ------------------------------------------------------------------ #
    # Object helpers                                                       #
    # ------------------------------------------------------------------ #

    def get_objects_at(self, x: int, y: int) -> List[WorldObject]:
        return [o for o in self.objects.values() if o.x == x and o.y == y and o.active and not o.collected]

    def get_nearby_objects(self, x: int, y: int, radius: int = 1) -> List[WorldObject]:
        result = []
        for dx in range(-radius, radius + 1):
            for dy in range(-radius, radius + 1):
                if dx == 0 and dy == 0:
                    result.extend(self.get_objects_at(x, y))
                else:
                    result.extend(self.get_objects_at(x + dx, y + dy))
        return result

    def collect_object(self, obj_id: str) -> bool:
        """Mark object as collected and give loot to player."""
        obj = self.objects.get(obj_id)
        if obj is None or obj.collected or not obj.active:
            return False

        player = self.player
        success = True

        # resource grants
        if obj.gives_food > 0:
            added = player.add_item(Item.FOOD, obj.gives_food)
            if added:
                player.messages.append(f"🍖 +{obj.gives_food} food")
        if obj.gives_water > 0:
            added = player.add_item(Item.WATER, obj.gives_water)
            if added:
                player.messages.append(f"💧 +{obj.gives_water} water")
        if obj.gives_wood > 0:
            added = player.add_item(Item.WOOD, obj.gives_wood)
            if added:
                player.messages.append(f"🪵 +{obj.gives_wood} wood")
        if obj.gives_medicine > 0:
            added = player.add_item(Item.MEDICINE, obj.gives_medicine)
            if added:
                player.messages.append(f"💊 +{obj.gives_medicine} medicine")
        if obj.gives_battery > 0:
            player.has_battery = True
            player.add_item(Item.BATTERY, obj.gives_battery)
            player.messages.append("🔋 Found the battery!")
        if obj.gives_map:
            player.has_map = True
            player.add_item(Item.MAP)
            player.messages.append("🗺️ Acquired island map!")
        if obj.restores_energy > 0:
            player.energy = min(player.cfg.energy_start, player.energy + obj.restores_energy)
            player.messages.append(f"⚡ +{obj.restores_energy} energy")
        if obj.restores_health > 0:
            player.health = min(player.cfg.health_start, player.health + obj.restores_health)
            player.messages.append(f"❤️ +{obj.restores_health} HP")

        obj.collected = True
        self.stats["resources_collected"] += 1

        # schedule consequence if applicable
        self._schedule_object_consequence(obj)
        return True

    def _schedule_object_consequence(self, obj: WorldObject):
        """Schedule delayed consequences for specific object interactions."""
        if not obj.consequence_id:
            return

        delay = max(8, int(12 * self.cfg.consequence_delay_factor))

        if obj.consequence_id == "tree_cut_1":
            did = self.consequences.record_decision(
                turn=self.turn,
                player_pos=(self.player.x, self.player.y),
                action="cut_tree",
                description=f"Cut down {obj.name} near ({obj.x},{obj.y})",
                immediate_result=f"Gained {obj.gives_wood} wood",
                location_name="Eastern Clearing",
            )
            self.consequences.schedule_event(
                source_decision_id=did,
                trigger_turn=self.turn + delay,
                description="The cleared area is battered by the storm. A hazard appears at the tree's old location.",
                effect_key="create_hazard",
                effect_params={"x": obj.x, "y": obj.y, "radius": 1, "storm": True},
                causal_text=f"BUTTERFLY EFFECT: You cut the tree at ({obj.x},{obj.y}) on turn {self.turn}. The storm now ravages the exposed clearing!",
            )

        elif obj.consequence_id in ("tree_cut_A", "tree_cut_D"):
            did = self.consequences.record_decision(
                turn=self.turn,
                player_pos=(self.player.x, self.player.y),
                action="cut_tree",
                description=f"Cut down {obj.name}",
                immediate_result=f"Gained {obj.gives_wood} wood",
                location_name=obj.name,
            )
            self.consequences.schedule_event(
                source_decision_id=did,
                trigger_turn=self.turn + delay,
                description="The exposed terrain floods during the next rain. A hazard appears.",
                effect_key="create_hazard",
                effect_params={"x": obj.x, "y": obj.y, "radius": 1, "storm": True},
                causal_text=f"BUTTERFLY EFFECT: Cutting {obj.name} removed shelter. The area is now hazardous!",
            )

    # ------------------------------------------------------------------ #
    # Interaction helpers                                                  #
    # ------------------------------------------------------------------ #

    def interact_with(self, obj_id: str) -> str:
        """
        High-level interaction dispatcher.
        Returns a result message string.
        """
        obj = self.objects.get(obj_id)
        if obj is None or not obj.active or obj.collected:
            return "Nothing to interact with."

        p = self.player

        if obj.obj_type == ObjType.TREE:
            return self._interact_tree(obj)

        if obj.obj_type == ObjType.SUPPLY_CACHE:
            self.collect_object(obj_id)
            return f"Searched {obj.name}. Supplies collected!"

        if obj.obj_type == ObjType.CAMP:
            p.rest(self.cfg.energy_regen_rest)
            self.visited_camp = True
            # collect map if present
            for mid, mobj in self.objects.items():
                if mobj.obj_type == ObjType.MAP_FRAGMENT and mobj.x == obj.x and mobj.y == obj.y:
                    self.collect_object(mid)
            return f"⛺ Rested at {obj.name}. Energy restored."

        if obj.obj_type == ObjType.CAVE:
            return self._interact_cave(obj)

        if obj.obj_type == ObjType.WATER_SOURCE:
            self.collect_object(obj_id)
            return f"💧 Drank from {obj.name}."

        if obj.obj_type == ObjType.INJURED_NPC:
            return self._interact_npc(obj)

        if obj.obj_type == ObjType.ANIMAL:
            return self._interact_animal(obj)

        if obj.obj_type == ObjType.RADIO_BEACON:
            return self._interact_beacon(obj)

        if obj.obj_type == ObjType.RESCUE_POINT:
            return self._interact_rescue(obj)

        if obj.collectible:
            self.collect_object(obj_id)
            return f"Picked up {obj.name}."

        return f"Inspected {obj.name}: {obj.description}"

    def _interact_tree(self, obj: WorldObject) -> str:
        p = self.player
        cost_energy = int(10 * self.cfg.energy_per_move_base)
        if p.energy < cost_energy:
            return "Not enough energy to cut the tree."
        p.energy -= cost_energy
        # schedule consequence then collect
        self._schedule_object_consequence(obj)
        if obj.gives_wood > 0:
            p.add_item(Item.WOOD, obj.gives_wood)
            p.messages.append(f"🪵 Chopped tree: +{obj.gives_wood} wood")
        obj.collected = True
        self.stats["resources_collected"] += 1
        return f"🪵 Chopped {obj.name}. Gained {obj.gives_wood} wood."

    def _interact_cave(self, obj: WorldObject) -> str:
        p = self.player
        p.explored_cave = True
        self.side_objectives_done.add("explore_cave")
        self.stats["side_objectives"] = len(self.side_objectives_done)

        # Reveal hidden battery
        if self._battery_in_cave:
            batt = self.objects.get(self._battery_in_cave)
            if batt and not batt.active:
                batt.active = True
                batt.x, batt.y = obj.x, obj.y
                # Immediately collect
                self.collect_object(self._battery_in_cave)
                return f"🕳️ Explored {obj.name}! Found and collected the battery!"
        return f"🕳️ Explored {obj.name}. It's dark and damp inside. No battery here."

    def _interact_npc(self, obj: WorldObject) -> str:
        p = self.player
        if not p.has_item(Item.MEDICINE):
            return f"🤕 {obj.name} needs medicine. You don't have any."
        p.remove_item(Item.MEDICINE)
        p.helped_npc = True
        obj.active = False
        self.side_objectives_done.add("help_npc")
        self.stats["side_objectives"] = len(self.side_objectives_done)

        # Schedule reward: NPC provides supplies later
        did = self.consequences.record_decision(
            turn=self.turn,
            player_pos=(p.x, p.y),
            action="help_npc",
            description=f"Used medicine to help {obj.name}",
            immediate_result="Used 1 medicine",
            location_name=obj.name,
        )
        delay = max(6, int(10 * self.cfg.consequence_delay_factor))
        self.consequences.schedule_event(
            source_decision_id=did,
            trigger_turn=self.turn + delay,
            description=f"The explorer you saved returns with supplies!",
            effect_key="npc_reward",
            effect_params={"food": 2, "water": 2},
            causal_text=f"BUTTERFLY EFFECT: You helped the injured explorer on turn {self.turn}. They brought you supplies!",
        )
        return f"💊 Helped {obj.name}! Used 1 medicine. They'll remember your kindness."

    def _interact_animal(self, obj: WorldObject) -> str:
        p = self.player
        # Record decision and schedule consequence
        did = self.consequences.record_decision(
            turn=self.turn,
            player_pos=(p.x, p.y),
            action="disturb_animal",
            description=f"Disturbed {obj.name} at ({obj.x},{obj.y})",
            immediate_result="Animal startled",
            location_name=obj.name,
        )
        delay = max(5, int(8 * self.cfg.consequence_delay_factor))
        self.consequences.schedule_event(
            source_decision_id=did,
            trigger_turn=self.turn + delay,
            description=f"The disturbed animal returns and blocks a path!",
            effect_key="animal_hazard",
            effect_params={"x": obj.x, "y": obj.y},
            causal_text=f"BUTTERFLY EFFECT: You disturbed the {obj.name} on turn {self.turn}. It has blocked a path!",
        )
        # Make wildlife aggressive
        for wa in self.wildlife:
            if abs(wa.x - obj.x) <= 2 and abs(wa.y - obj.y) <= 2:
                wa.disturb(aggressive=False)
        return f"🦊 You disturbed {obj.name}! It fled. Something may change later…"

    def _interact_beacon(self, obj: WorldObject) -> str:
        p = self.player
        if p.beacon_activated:
            return "📡 Beacon already activated!"
        if not p.has_battery:
            return "📡 The beacon needs a battery. Find one first."
        if not p.beacon_repaired:
            if not p.has_item(Item.WOOD, 2):
                need = 2 - p.inventory.get(Item.WOOD, 0)
                return f"🔧 Need {need} more wood to repair the beacon frame."
            p.remove_item(Item.WOOD, 2)
            p.beacon_repaired = True
            self.mission_stage = MissionStage.ACTIVATE_BEACON
            p.messages.append("🔧 Beacon frame repaired!")
            return "🔧 Repaired the beacon frame! Now activate it."
        # can activate
        p.beacon_activated = True
        self._victory()
        return "📡 BEACON ACTIVATED! Rescue is on the way!"

    def _interact_rescue(self, obj: WorldObject) -> str:
        if self.player.beacon_activated:
            self._victory()
            return "🚁 Rescue helicopter inbound! You survived!"
        return "🚁 This is the rescue landing zone. Activate the beacon first."

    # ------------------------------------------------------------------ #
    # Consequence effect application                                      #
    # ------------------------------------------------------------------ #

    def _apply_consequence(self, event):
        key = event.effect_key
        params = event.effect_params

        self.player.messages.append(f"🦋 {event.causal_text}")

        if key == "create_hazard":
            x, y = params["x"], params["y"]
            r = params.get("radius", 1)
            if params.get("storm"):
                self.storm_active = True
                self.storm_turns_remaining = 8
                self.player.messages.append("🌩️ A storm sweeps through!")
            for dx in range(-r, r + 1):
                for dy in range(-r, r + 1):
                    hx, hy = x + dx, y + dy
                    if self._in_bounds(hx, hy):
                        self.add_hazard(hx, hy)
            self.player.messages.append(f"⚠️ New hazard zones created around ({x},{y}).")

        elif key == "npc_reward":
            food = params.get("food", 2)
            water = params.get("water", 2)
            self.player.add_item(Item.FOOD, food)
            self.player.add_item(Item.WATER, water)
            self.player.messages.append(f"🎁 Received {food} food and {water} water from the explorer!")

        elif key == "animal_hazard":
            x, y = params["x"], params["y"]
            self.add_hazard(x, y)
            self.add_hazard(x + 1, y)
            self.player.messages.append("⚠️ A disturbed animal has blocked a nearby path!")

        elif key == "bridge_damaged":
            x, y = params.get("x", 0), params.get("y", 0)
            self.set_terrain(x, y, Terrain.WATER)
            self.player.messages.append("🌊 A flooded path is now impassable!")

    def _clear_storm_hazards(self):
        self.hazard_cells.clear()

    # ------------------------------------------------------------------ #
    # Mission progression                                                  #
    # ------------------------------------------------------------------ #

    def _check_mission_progress(self):
        p = self.player
        stage = self.mission_stage

        if stage == MissionStage.EXPLORE:
            # advance if player has explored enough or found camp
            if self.visited_camp or len(self.explored) > 30:
                self.mission_stage = MissionStage.FIND_CAMP
                p.messages.append("📍 Objective updated: Find the abandoned camp.")

        elif stage == MissionStage.FIND_CAMP:
            if self.visited_camp:
                self.mission_stage = MissionStage.COLLECT_BATTERY
                p.messages.append("📍 Objective updated: Find a battery for the beacon.")

        elif stage == MissionStage.COLLECT_BATTERY:
            if p.has_battery:
                self.mission_stage = MissionStage.REPAIR_BEACON
                p.messages.append("📍 Objective updated: Repair the radio beacon.")

        elif stage == MissionStage.REPAIR_BEACON:
            if p.beacon_repaired:
                self.mission_stage = MissionStage.ACTIVATE_BEACON
                p.messages.append("📍 Objective updated: Activate the rescue beacon.")

        elif stage == MissionStage.ACTIVATE_BEACON:
            if p.beacon_activated:
                self.mission_stage = MissionStage.RESCUED

    # ------------------------------------------------------------------ #
    # Victory / defeat                                                     #
    # ------------------------------------------------------------------ #

    def _victory(self):
        self.state = "victory"
        self.mission_stage = MissionStage.RESCUED
        self.player.messages.append("🏆 VICTORY! Rescue is coming!")

    def _defeat(self, reason: str):
        self.state = "defeat"
        self.defeat_reason = reason
        self.player.messages.append(f"💀 GAME OVER: {reason}")

    # ------------------------------------------------------------------ #
    # Exploration tracking                                                 #
    # ------------------------------------------------------------------ #

    def _mark_explored(self, x: int, y: int):
        for dx in range(-1, 2):
            for dy in range(-1, 2):
                nx, ny = x + dx, y + dy
                if self._in_bounds(nx, ny):
                    pos = (nx, ny)
                    if pos not in self.explored:
                        self.explored.add(pos)
                        self.stats["cells_explored"] = len(self.explored)

    def is_explored(self, x: int, y: int) -> bool:
        return (x, y) in self.explored

    # ------------------------------------------------------------------ #
    # Agent placement helper                                               #
    # ------------------------------------------------------------------ #

    def _place_agent(self, agent, x: int, y: int):
        try:
            self._grid.place_agent(agent, (x, y))
        except Exception:
            pass   # ignore placement errors from stub grid

    # ------------------------------------------------------------------ #
    # Snapshot for comparison mode                                        #
    # ------------------------------------------------------------------ #

    def get_stats_snapshot(self) -> Dict[str, Any]:
        p = self.player
        return {
            "turn":              self.turn,
            "turns_used":        self.turn,
            "turns_remaining":   self.turns_remaining,
            "health":            p.health,
            "energy":            p.energy,
            "hunger":            p.hunger,
            "thirst":            p.thirst,
            "inventory":         dict(p.inventory),
            "cells_explored":    len(self.explored),
            "resources":         self.stats.get("resources_collected", 0),
            "side_objectives":   self.stats.get("side_objectives", 0),
            "state":             self.state,
            "mission_stage":     self.mission_stage,
            "damage_taken":      self.cfg.health_start - p.health,
            "hazard_cells":      len(self.hazard_cells),
            "decisions_made":    len(self.consequences.get_all_decisions()),
            "events_fired":      len(self.consequences.get_fired_events()),
        }

    def mission_objective_text(self) -> str:
        return STAGE_LABELS.get(self.mission_stage, "???")
