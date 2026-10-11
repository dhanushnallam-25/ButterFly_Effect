"""
Decision Engine — utility-function based action evaluation and AI hints.

U(a) = Reward(a) - λ × Risk(a) - μ × ResourceCost(a)
"""
from __future__ import annotations
from typing import Any, Dict, List, Tuple, TYPE_CHECKING

if TYPE_CHECKING:
    from model.island_model import IslandModel

from model.world_entities import ObjType, Terrain, WALKABLE_TERRAIN
from game.game_rules import Item, MissionStage


# Risk sensitivity — how much to penalise dangerous actions
LAMBDA = 0.6
# Resource sensitivity — how much to penalise resource-expensive actions
MU = 0.4


def _clamp(v: float, lo: float = 0.0, hi: float = 100.0) -> float:
    return max(lo, min(hi, v))


class DecisionEngine:
    """
    Evaluates possible actions using a utility function and generates
    context-aware AI hints.

    All reasoning is based on the actual game state — no external AI.
    """

    def __init__(self, model: "IslandModel"):
        self._model = model

    # ------------------------------------------------------------------ #
    # Public                                                               #
    # ------------------------------------------------------------------ #

    def suggest(self, model: "IslandModel") -> str:
        """Return a human-readable suggestion based on the current state."""
        p = model.player

        # Critical resource warnings
        if p.health < 20:
            if p.has_item(Item.MEDICINE):
                return "⚠️ Your health is critically low! Use medicine immediately (press the 💊 button)."
            return "⚠️ Your health is critically low! Find medicine or food urgently."

        if p.thirst >= 8:
            if p.has_item(Item.WATER):
                return "💧 You are dangerously dehydrated. Drink water now!"
            ws = self._nearest_water_source(model)
            if ws:
                return f"💧 Find water urgently. Nearest source: ({ws.x},{ws.y})."
            return "💧 Find water urgently. Search nearby supply caches."

        if p.hunger >= 8:
            if p.has_item(Item.FOOD):
                return "🍖 You are starving. Eat food now!"
            return "🍖 Find food. Check nearby supply caches."

        if p.energy < 20:
            camp = self._nearest_camp(model)
            if camp:
                return f"😓 Energy low. Rest at the nearby camp ({camp.x},{camp.y}) to recover."
            return "😓 Energy low. Find a camp to rest."

        # Mission-specific hints
        stage = model.mission_stage

        if stage == MissionStage.EXPLORE:
            return "🗺️ Explore the island. Move towards the centre to discover the camp."

        if stage == MissionStage.FIND_CAMP:
            camp = self._nearest_camp(model)
            if camp:
                return f"⛺ Head to the abandoned camp at ({camp.x},{camp.y}) to rest and find a map."
            return "⛺ Search for the abandoned camp — explore more of the island."

        if stage == MissionStage.COLLECT_BATTERY:
            cave = self._nearest_cave(model)
            if cave:
                return f"🔋 Find the battery. Check the cave at ({cave.x},{cave.y})."
            return "🔋 Look for a battery in caves or supply caches."

        if stage == MissionStage.REPAIR_BEACON:
            wood_count = p.inventory.get(Item.WOOD, 0)
            if wood_count < 2:
                tree = self._nearest_tree(model)
                if tree:
                    return f"🪵 You need {2 - wood_count} more wood. Cut the tree at ({tree.x},{tree.y})."
                return f"🪵 Find wood to repair the beacon. Look for trees or wood piles."
            beacon = self._nearest_beacon(model)
            if beacon:
                return f"🔧 You have enough wood. Head to the beacon at ({beacon.x},{beacon.y}) to repair it."

        if stage == MissionStage.ACTIVATE_BEACON:
            beacon = self._nearest_beacon(model)
            if beacon:
                return f"📡 Battery and repairs ready. Go activate the beacon at ({beacon.x},{beacon.y})!"

        # Utility-based general suggestion
        best = self._best_action(model)
        if best:
            return best

        return "🧭 Continue exploring. Check nearby objects and manage your resources."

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
        best = None
        best_dist = float("inf")
        for obj in model.objects.values():
            if obj.obj_type == obj_type and obj.active and not obj.collected:
                d = abs(obj.x - p.x) + abs(obj.y - p.y)
                if d < best_dist:
                    best_dist = d
                    best = obj
        return best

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
