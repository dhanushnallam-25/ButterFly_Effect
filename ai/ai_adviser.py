"""AI adviser — public-facing wrapper around DecisionEngine."""
from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from model.island_model import IslandModel

from ai.decision_engine import DecisionEngine


class AIAdviser:
    """
    Thin wrapper that exposes the AI suggestion system to external callers.

    The adviser only uses information that the player has legitimately discovered
    (explored cells, collected items, active objects).
    """

    def __init__(self, model: "IslandModel"):
        self._engine = DecisionEngine(model)
        self._model = model

    def get_hint(self) -> str:
        """Return a contextual, state-grounded suggestion."""
        return self._engine.suggest(self._model)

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
