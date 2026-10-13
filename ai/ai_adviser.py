"""AI adviser — public-facing wrapper around DecisionEngine and A* pathfinding."""
from __future__ import annotations
from typing import Any, Dict, List, Optional, Tuple, TYPE_CHECKING

if TYPE_CHECKING:
    from model.island_model import IslandModel

from ai.decision_engine import DecisionEngine
from ai.astar import astar


class AIAdviser:
    """
    Exposes the AI suggestion system and A* pathfinding to external callers.

    Combines utility-based decision theory with A* graph search to provide
    actionable, state-grounded guidance.
    """

    def __init__(self, model: "IslandModel"):
        self._engine = DecisionEngine(model)
        self._model = model

    def get_hint(self) -> str:
        """Return a contextual, state-grounded suggestion."""
        return self._engine.suggest(self._model)

    def get_hint_and_target(self) -> Tuple[str, Optional[Tuple[int, int]], Dict[str, Any]]:
        """Return suggestion text along with target coordinates and metadata."""
        return self._engine.suggest_action_and_target(self._model)

    def compute_route(self, goal: Tuple[int, int]) -> Optional[List[Tuple[int, int]]]:
        """Compute shortest path to goal using A* pathfinding."""
        p = self._model.player
        return astar(
            start=(p.x, p.y),
            goal=goal,
            width=self._model.width,
            height=self._model.height,
            is_walkable=self._model.is_walkable,
        )

    def evaluate(self, action: str) -> float:
        """Return the utility score for a named action string."""
        return self._engine.evaluate_action(action, self._model)

    def top_actions(self, n: int = 3):
        """Return the top-n recommended actions sorted by utility."""
        candidates = ["eat", "drink", "use_medicine", "rest", "explore",
                      "collect_supply", "cut_tree", "help_npc", "enter_cave"]
        scored = sorted(
            [(self._engine.evaluate_action(a, self._model), a) for a in candidates],
            reverse=True,
        )
        return scored[:n]
