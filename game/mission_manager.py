"""
Mission manager — higher-level mission tracking helper.

This is a thin helper over IslandModel; it does not duplicate game state.
"""
from __future__ import annotations
from typing import Dict, List, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from model.island_model import IslandModel

from game.game_rules import MissionStage, STAGE_LABELS


SIDE_OBJECTIVES = {
    "explore_cave":  "🕳️ Explore the cave",
    "help_npc":      "🤕 Help the injured explorer",
    "find_map":      "🗺️ Find the island map",
    "find_food_cache": "📦 Discover a hidden supply cache",
}


class MissionManager:
    """
    Provides mission status queries without duplicating model state.
    """

    def __init__(self, model: "IslandModel"):
        self._model = model

    def current_stage(self) -> str:
        return self._model.mission_stage

    def stage_label(self) -> str:
        return STAGE_LABELS.get(self._model.mission_stage, "???")

    def is_complete(self) -> bool:
        return self._model.mission_stage == MissionStage.RESCUED

    def side_objectives_summary(self) -> List[Dict]:
        done = self._model.side_objectives_done
        return [
            {
                "id":    sid,
                "label": label,
                "done":  sid in done,
            }
            for sid, label in SIDE_OBJECTIVES.items()
        ]

    def score(self) -> int:
        """
        Compute a simple score based on survival, exploration, and decisions.
        """
        m = self._model
        p = m.player
        score = 0

        # Turns remaining (time bonus)
        score += m.turns_remaining * 2

        # Health
        score += p.health

        # Cells explored
        score += len(m.explored) * 2

        # Resources collected
        score += m.stats.get("resources_collected", 0) * 5

        # Side objectives
        score += len(m.side_objectives_done) * 50

        # Consequences survived
        score += len(m.consequences.get_fired_events()) * 10

        # Victory bonus
        if m.state == "victory":
            score += 500

        return max(0, score)

    def progress_pct(self) -> float:
        """Return 0–100 representing mission completion."""
        stages = [
            MissionStage.EXPLORE,
            MissionStage.FIND_CAMP,
            MissionStage.COLLECT_BATTERY,
            MissionStage.REPAIR_BEACON,
            MissionStage.ACTIVATE_BEACON,
            MissionStage.RESCUED,
        ]
        try:
            idx = stages.index(self._model.mission_stage)
            return round(idx / (len(stages) - 1) * 100, 1)
        except ValueError:
            return 0.0
