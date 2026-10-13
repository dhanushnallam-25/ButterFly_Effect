"""
Decision Engine — utility-function based action evaluation and AI hints.

U(a) = Reward(a) - λ × Risk(a) - μ × ResourceCost(a)
"""
from __future__ import annotations
from typing import Any, Dict, List, Optional, Tuple, TYPE_CHECKING

if TYPE_CHECKING:
    from model.island_model import IslandModel

from model.world_entities import ObjType, Terrain, WALKABLE_TERRAIN
from game.game_rules import Item, MissionStage
from ai.astar import astar


# Risk sensitivity — how much to penalise dangerous actions
LAMBDA = 0.6
# Resource sensitivity — how much to penalise resource-expensive actions
MU = 0.4


def _clamp(v: float, lo: float = 0.0, hi: float = 100.0) -> float:
    return max(lo, min(hi, v))


class DecisionEngine:
    """
    Evaluates possible actions using a utility function and generates
    context-aware AI hints combined with A* pathfinding.

    All reasoning is based on the actual game state — no external AI.
    """

    def __init__(self, model: "IslandModel"):
        self._model = model

    # ------------------------------------------------------------------ #
    # Public                                                               #
    # ------------------------------------------------------------------ #

    def suggest(self, model: "IslandModel") -> str:
        """Return a human-readable suggestion based on the current state."""
        text, _, _ = self.suggest_action_and_target(model)
        return text

    def suggest_action_and_target(
        self, model: "IslandModel"
    ) -> Tuple[str, Optional[Tuple[int, int]], Dict[str, Any]]:
        """
        Evaluate optimal action and identify target coordinates for navigation.
        Returns:
            (suggestion_text, target_coordinates_or_None, metadata_dict)
        """
        p = model.player

        # 1. Critical survival warnings
        if p.health < 20:
            if p.has_item(Item.MEDICINE):
                u = self.evaluate_action("use_medicine", model)
                return (
                    f"⚠️ Health critically low! Use medicine immediately (press 💊 Medicine) [Utility U={u:.1f}].",
                    None,
                    {"action": "use_medicine", "target": None, "utility": u},
                )
            med = self._nearest_of_type(model, ObjType.MEDICINE) or self._nearest_supply(model)
            if med:
                return (
                    f"⚠️ Health critically low! Emergency medical supplies located at ({med.x},{med.y}).",
                    (med.x, med.y),
                    {"action": "collect_medicine", "target": (med.x, med.y), "utility": 40.0},
                )
            return ("⚠️ Health critically low! Find medicine or food urgently.", None, {"action": "survive"})

        if p.thirst >= 8:
            if p.has_item(Item.WATER):
                u = self.evaluate_action("drink", model)
                return (
                    f"💧 Dangerously dehydrated. Drink water immediately (press 💧 Drink) [Utility U={u:.1f}]!",
                    None,
                    {"action": "drink", "target": None, "utility": u},
                )
            ws = self._nearest_water_source(model)
            if ws:
                return (
                    f"💧 Find water urgently. Freshwater source located at ({ws.x},{ws.y}).",
                    (ws.x, ws.y),
                    {"action": "drink_source", "target": (ws.x, ws.y), "utility": 30.0},
                )
            sup = self._nearest_supply(model)
            if sup:
                return (
                    f"💧 Find water urgently. Search supply cache at ({sup.x},{sup.y}).",
                    (sup.x, sup.y),
                    {"action": "collect_supply", "target": (sup.x, sup.y), "utility": 25.0},
                )
            return ("💧 Find water urgently. Search nearby supply caches.", None, {"action": "find_water"})

        if p.hunger >= 8:
            if p.has_item(Item.FOOD):
                u = self.evaluate_action("eat", model)
                return (
                    f"🍖 Starving! Eat rations now (press 🍖 Eat) [Utility U={u:.1f}]!",
                    None,
                    {"action": "eat", "target": None, "utility": u},
                )
            sup = self._nearest_of_type(model, ObjType.FOOD_ITEM) or self._nearest_supply(model)
            if sup:
                return (
                    f"🍖 Starving! Rations located at ({sup.x},{sup.y}).",
                    (sup.x, sup.y),
                    {"action": "collect_food", "target": (sup.x, sup.y), "utility": 30.0},
                )
            return ("🍖 Find food. Check nearby supply caches.", None, {"action": "find_food"})

        if p.energy < 20:
            camp = self._nearest_camp(model)
            if camp:
                u = self.evaluate_action("rest", model)
                return (
                    f"😓 Energy critically low. Rest at the camp at ({camp.x},{camp.y}) to recover [Utility U={u:.1f}].",
                    (camp.x, camp.y),
                    {"action": "rest", "target": (camp.x, camp.y), "utility": u},
                )
            return ("😓 Energy low. Find a camp to rest.", None, {"action": "rest"})

        # 2. Mission-specific progression hints
        stage = model.mission_stage

        if stage == MissionStage.EXPLORE:
            camp = self._nearest_camp(model)
            if camp and model.is_explored(camp.x, camp.y):
                return (
                    f"🗺️ Proceed to the abandoned camp at ({camp.x},{camp.y}) to recover the island map.",
                    (camp.x, camp.y),
                    {"action": "explore_to_camp", "target": (camp.x, camp.y)},
                )
            unexplored = self._nearest_unexplored(model)
            if unexplored:
                return (
                    f"🗺️ Explore uncharted territory towards ({unexplored[0]},{unexplored[1]}) to discover the camp.",
                    unexplored,
                    {"action": "explore", "target": unexplored},
                )
            return ("🗺️ Explore the island. Move towards the centre to discover the camp.", None, {"action": "explore"})

        if stage == MissionStage.FIND_CAMP:
            camp = self._nearest_camp(model)
            if camp:
                return (
                    f"⛺ Head to the abandoned camp at ({camp.x},{camp.y}) to rest and collect the island map.",
                    (camp.x, camp.y),
                    {"action": "find_camp", "target": (camp.x, camp.y)},
                )
            unexplored = self._nearest_unexplored(model)
            return ("⛺ Search for the abandoned camp — explore uncharted areas.", unexplored, {"action": "find_camp", "target": unexplored})

        if stage == MissionStage.COLLECT_BATTERY:
            battery = self._nearest_of_type(model, ObjType.BATTERY)
            if battery:
                return (
                    f"🔋 Retrieve the emergency battery at ({battery.x},{battery.y}) for the radio beacon.",
                    (battery.x, battery.y),
                    {"action": "collect_battery", "target": (battery.x, battery.y)},
                )
            cave = self._nearest_cave(model)
            if cave:
                return (
                    f"🔋 Find the beacon battery. Investigate the cave at ({cave.x},{cave.y}).",
                    (cave.x, cave.y),
                    {"action": "enter_cave", "target": (cave.x, cave.y)},
                )
            sup = self._nearest_supply(model)
            if sup:
                return (
                    f"🔋 Look for a battery in supply cache at ({sup.x},{sup.y}).",
                    (sup.x, sup.y),
                    {"action": "collect_supply", "target": (sup.x, sup.y)},
                )
            return ("🔋 Look for a battery in caves or supply caches.", None, {"action": "find_battery"})

        if stage == MissionStage.REPAIR_BEACON:
            wood_count = p.inventory.get(Item.WOOD, 0)
            if wood_count < 2:
                needed = 2 - wood_count
                tree = self._nearest_tree(model) or self._nearest_of_type(model, ObjType.WOOD_PILE)
                if tree:
                    u = self.evaluate_action("cut_tree", model)
                    return (
                        f"🪵 You need {needed} more wood to repair beacon. Gather timber at ({tree.x},{tree.y}) [Utility U={u:.1f}].",
                        (tree.x, tree.y),
                        {"action": "cut_tree", "target": (tree.x, tree.y), "utility": u},
                    )
                return ("🪵 Find wood to repair the beacon frame.", None, {"action": "find_wood"})
            beacon = self._nearest_beacon(model)
            if beacon:
                return (
                    f"🔧 You have collected sufficient wood! Head to the beacon at ({beacon.x},{beacon.y}) to repair it.",
                    (beacon.x, beacon.y),
                    {"action": "repair_beacon", "target": (beacon.x, beacon.y)},
                )

        if stage == MissionStage.ACTIVATE_BEACON:
            beacon = self._nearest_beacon(model)
            if beacon:
                return (
                    f"📡 Beacon repairs complete! Go to the radio beacon at ({beacon.x},{beacon.y}) to activate it and call rescue!",
                    (beacon.x, beacon.y),
                    {"action": "activate_beacon", "target": (beacon.x, beacon.y)},
                )

        # 3. Utility-based general suggestion
        candidates = ["eat", "drink", "use_medicine", "rest", "explore", "collect_supply", "cut_tree", "help_npc", "enter_cave"]
        scored = [(self.evaluate_action(a, model), a) for a in candidates]
        scored.sort(reverse=True)
        best_score, best_action = scored[0]

        if best_action == "eat" and p.has_item(Item.FOOD):
            return (f"🍖 Replenish hunger with food [Utility U={best_score:.1f}].", None, {"action": "eat", "utility": best_score})
        elif best_action == "drink" and p.has_item(Item.WATER):
            return (f"💧 Quench thirst with water [Utility U={best_score:.1f}].", None, {"action": "drink", "utility": best_score})
        elif best_action == "use_medicine" and p.has_item(Item.MEDICINE):
            return (f"💊 Treat injuries with medicine [Utility U={best_score:.1f}].", None, {"action": "use_medicine", "utility": best_score})
        elif best_action == "rest":
            camp = self._nearest_camp(model)
            target = (camp.x, camp.y) if camp else None
            return (f"😴 Rest at camp to restore energy [Utility U={best_score:.1f}].", target, {"action": "rest", "target": target, "utility": best_score})
        elif best_action == "collect_supply":
            sup = self._nearest_supply(model)
            target = (sup.x, sup.y) if sup else None
            return (f"📦 Scavenge nearby supplies [Utility U={best_score:.1f}].", target, {"action": "collect_supply", "target": target, "utility": best_score})
        elif best_action == "help_npc":
            npc = self._nearest_of_type(model, ObjType.INJURED_NPC)
            target = (npc.x, npc.y) if npc else None
            return (f"🤝 Assist the injured survivor [Utility U={best_score:.1f}].", target, {"action": "help_npc", "target": target, "utility": best_score})
        elif best_action == "cut_tree":
            tree = self._nearest_tree(model)
            target = (tree.x, tree.y) if tree else None
            return (f"🪵 Harvest timber [Utility U={best_score:.1f}].", target, {"action": "cut_tree", "target": target, "utility": best_score})
        elif best_action == "enter_cave":
            cave = self._nearest_cave(model)
            target = (cave.x, cave.y) if cave else None
            return (f"🪨 Explore cave [Utility U={best_score:.1f}].", target, {"action": "enter_cave", "target": target, "utility": best_score})

        unexp = self._nearest_unexplored(model)
        return ("🧭 Continue exploring uncharted areas to manage resources and complete objectives.", unexp, {"action": "explore", "target": unexp})

    def evaluate_action(self, action: str, model: "IslandModel") -> float:
        """Return a utility score for a named action."""
        p = model.player
        reward = self._reward(action, model)
        risk   = self._risk(action, model)
        cost   = self._cost(action, model)
        return _clamp(reward - LAMBDA * risk - MU * cost)

    # ------------------------------------------------------------------ #
    # Reward, Risk, Cost components                                        #
    # ------------------------------------------------------------------ #

    def _reward(self, action: str, model: "IslandModel") -> float:
        p = model.player
        if action == "eat":
            return 30.0 if p.hunger >= 5 else 5.0
        if action == "drink":
            return 30.0 if p.thirst >= 5 else 5.0
        if action == "use_medicine":
            return 40.0 if p.health < 40 else 10.0
        if action == "rest":
            return 25.0 if p.energy < 30 else 8.0
        if action == "cut_tree":
            return 15.0  # wood is useful but has consequences
        if action == "collect_supply":
            return 20.0
        if action == "explore":
            return 10.0
        if action == "help_npc":
            return 18.0  # long-term payoff
        return 0.0

    def _risk(self, action: str, model: "IslandModel") -> float:
        p = model.player
        nearby_hazard = any(
            model.has_hazard(p.x + dx, p.y + dy)
            for dx in (-1, 0, 1) for dy in (-1, 0, 1)
        )
        if action == "cut_tree":
            return 20.0  # butterfly effect risk
        if action == "explore" and nearby_hazard:
            return 30.0
        if action == "enter_cave":
            return 15.0
        return 0.0

    def _cost(self, action: str, model: "IslandModel") -> float:
        p = model.player
        if action == "cut_tree":
            return 10.0
        if action == "eat":
            return 5.0 if p.inventory.get(Item.FOOD, 0) <= 1 else 0.0
        if action == "drink":
            return 5.0 if p.inventory.get(Item.WATER, 0) <= 1 else 0.0
        return 0.0

    # ------------------------------------------------------------------ #
    # Best action suggestion                                               #
    # ------------------------------------------------------------------ #

    def _best_action(self, model: "IslandModel") -> str:
        candidates = ["eat", "drink", "use_medicine", "rest", "explore", "collect_supply"]
        scored = [(self.evaluate_action(a, model), a) for a in candidates]
        scored.sort(reverse=True)
        best_score, best_action = scored[0]
        if best_score < 5:
            return ""
        labels = {
            "eat":          "🍖 You should eat to reduce hunger.",
            "drink":        "💧 You should drink water to reduce thirst.",
            "use_medicine": "💊 Consider using medicine to restore health.",
            "rest":         "😴 Find a camp and rest to recover energy.",
            "explore":      "🗺️ Keep exploring to discover new resources.",
            "collect_supply": "📦 Collect nearby supplies.",
        }
        return labels.get(best_action, "")

    # ------------------------------------------------------------------ #
    # Object finders                                                       #
    # ------------------------------------------------------------------ #

    def _nearest_of_type(self, model: "IslandModel", obj_type: str):
        p = model.player
        candidates = [
            obj for obj in model.objects.values()
            if obj.obj_type == obj_type and obj.active and not obj.collected
        ]
        if not candidates:
            return None

        # Sort by Manhattan distance
        candidates.sort(key=lambda o: abs(o.x - p.x) + abs(o.y - p.y))

        # Check reachability using A* pathfinding
        for obj in candidates[:4]:
            path = astar(
                start=(p.x, p.y),
                goal=(obj.x, obj.y),
                width=model.width,
                height=model.height,
                is_walkable=model.is_walkable,
            )
            if path is not None:
                return obj

        return candidates[0]

    def _nearest_water_source(self, model):
        return self._nearest_of_type(model, ObjType.WATER_SOURCE)

    def _nearest_camp(self, model):
        return self._nearest_of_type(model, ObjType.CAMP)

    def _nearest_cave(self, model):
        return self._nearest_of_type(model, ObjType.CAVE)

    def _nearest_tree(self, model):
        return self._nearest_of_type(model, ObjType.TREE)

    def _nearest_beacon(self, model):
        return self._nearest_of_type(model, ObjType.RADIO_BEACON)

    def _nearest_supply(self, model: "IslandModel"):
        return self._nearest_of_type(model, ObjType.SUPPLY_CACHE)

    def _nearest_unexplored(self, model: "IslandModel") -> Optional[Tuple[int, int]]:
        p = model.player
        best = None
        best_dist = float("inf")
        for y in range(model.height):
            for x in range(model.width):
                if not model.is_explored(x, y) and model.is_walkable(x, y):
                    d = abs(x - p.x) + abs(y - p.y)
                    if d < best_dist:
                        best_dist = d
                        best = (x, y)
        return best
