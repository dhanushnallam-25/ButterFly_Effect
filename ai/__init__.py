"""AI subpackage — A* pathfinding, utility decision engine, and autonomous simulation."""
from ai.astar import astar, manhattan_heuristic
from ai.decision_engine import DecisionEngine
from ai.ai_adviser import AIAdviser
from ai.simulation import AISimulator

__all__ = [
    "astar",
    "manhattan_heuristic",
    "DecisionEngine",
    "AIAdviser",
    "AISimulator",
]
