"""
GameController — mediates all player actions between Solara UI and the Mesa model.

All gameplay-altering calls go through here to keep the UI layer thin.
"""
from __future__ import annotations
import copy
from typing import Any, Dict, List, Optional, Tuple

from model.island_model import IslandModel
from model.world_entities import ObjType, WorldObject
from ai.astar import astar
from ai.decision_engine import DecisionEngine
from ai.simulation import AISimulator
from game.game_rules import MissionStage


class GameController:
    """
    Facade over IslandModel.

    The Solara UI calls these methods instead of manipulating the model
    directly, ensuring that all state changes go through validated paths.
    """

    def __init__(self, layout_id: str, difficulty: str = "medium", seed: int = 42):
        self.layout_id = layout_id
        self.difficulty = difficulty
        self.seed = seed
        self.model: IslandModel = IslandModel(layout_id, difficulty, seed)
        self._decision_engine = DecisionEngine(self.model)
        self._event_log: List[str] = []
        self._max_log = 40

    # ------------------------------------------------------------------ #
    # Core game loop                                                       #
    # ------------------------------------------------------------------ #

    def advance_turn(self):
        """Advance one game turn (called after every meaningful player action)."""
        self.model.step()
        # Drain player message queue into event log
        msgs = self.model.player.pop_messages()
        for m in msgs:
            self._push_log(m)

    def _push_log(self, msg: str):
        self._event_log.append(msg)
        if len(self._event_log) > self._max_log:
            self._event_log.pop(0)

    # ------------------------------------------------------------------ #
    # Movement                                                             #
    # ------------------------------------------------------------------ #

    DIRECTION_MAP = {
        "up":    (0,  1),
        "down":  (0, -1),
        "left":  (-1, 0),
        "right": (1,  0),
        "w":     (0,  1),
        "s":     (0, -1),
        "a":     (-1, 0),
        "d":     (1,  0),
    }

    def move(self, direction: str) -> bool:
        """Move the player one step. Returns True on success."""
        if not self.model.player.is_alive():
            cause = self.model.player.death_cause()
            if self.model.state == "playing":
                self.model._defeat(cause)
            return False
        if not self._can_act():
            return False
        dx, dy = self.DIRECTION_MAP.get(direction.lower(), (0, 0))
        if dx == 0 and dy == 0:
            return False
        old_x, old_y = self.model.player.x, self.model.player.y
        ok = self.model.player.try_move(dx, dy)
        if ok:
            new_x, new_y = self.model.player.x, self.model.player.y
            self.model._mark_explored(new_x, new_y)
            self._push_log(f"➡️ Moved to ({new_x},{new_y})")
            self.advance_turn()
            self._update_astar_path_if_active()
        else:
            msgs = self.model.player.pop_messages()
            for m in msgs:
                self._push_log(m)
            if not self.model.player.is_alive():
                cause = self.model.player.death_cause()
                if self.model.state == "playing":
                    self.model._defeat(cause)
        return ok

    def move_to_cell(self, tx: int, ty: int) -> bool:
        """Click-to-move: move one step toward (tx, ty) using A*."""
        if not self.model.player.is_alive():
            cause = self.model.player.death_cause()
            if self.model.state == "playing":
                self.model._defeat(cause)
            return False
        if not self._can_act():
            return False
        px, py = self.model.player.x, self.model.player.y
        if abs(tx - px) + abs(ty - py) > 1:
            # compute path, move first step
            path = self._compute_astar(px, py, tx, ty)
            if not path:
                self._push_log(f"🚫 No path to ({tx},{ty}).")
                return False
            self.model.astar_path = path
            step = path[0]
            dx, dy = step[0] - px, step[1] - py
        else:
            dx, dy = tx - px, ty - py
            self.model.astar_path = []

        ok = self.model.player.try_move(dx, dy)
        if ok:
            new_x, new_y = self.model.player.x, self.model.player.y
            self.model._mark_explored(new_x, new_y)
            self._push_log(f"➡️ Moved to ({new_x},{new_y})")
            self.advance_turn()
        else:
            msgs = self.model.player.pop_messages()
            for m in msgs:
                self._push_log(m)
            if not self.model.player.is_alive():
                cause = self.model.player.death_cause()
                self.model._defeat(cause)
        return ok

    # ------------------------------------------------------------------ #
    # A* route suggestion                                                  #
    # ------------------------------------------------------------------ #

    def suggest_route(self, goal: Tuple[int, int]) -> List[Tuple[int, int]]:
        """Compute and store an A* path to goal. Returns path."""
        px, py = self.model.player.x, self.model.player.y
        path = self._compute_astar(px, py, goal[0], goal[1])
        if path:
            self.model.astar_path = path
            self._push_log(f"🗺️ Path to {goal}: {len(path)} steps.")
        else:
            self._push_log(f"🚫 No path found to {goal}.")
            self.model.astar_path = []
        return path

    def clear_route(self):
        self.model.astar_path = []

    def _compute_astar(self, sx: int, sy: int, gx: int, gy: int) -> Optional[List[Tuple[int, int]]]:
        def walkable(x, y):
            return self.model.is_walkable(x, y)
        return astar(
            start=(sx, sy),
            goal=(gx, gy),
            width=self.model.width,
            height=self.model.height,
            is_walkable=walkable,
        )

    def _update_astar_path_if_active(self):
        """Trim the stored path as the player moves along it."""
        if not self.model.astar_path:
            return
        px, py = self.model.player.x, self.model.player.y
        if self.model.astar_path and self.model.astar_path[0] == (px, py):
            self.model.astar_path.pop(0)

    # ------------------------------------------------------------------ #
    # Interaction                                                          #
    # ------------------------------------------------------------------ #

    def interact(self, obj_id: str) -> str:
        """Interact with a named object. Returns result string."""
        if not self._can_act():
            return "Game is not active."
        msg = self.model.interact_with(obj_id)
        self._push_log(msg)
        self.advance_turn()
        return msg

    def eat(self) -> str:
        if not self._can_act():
            return "Game is not active."
        ok = self.model.player.eat()
        msgs = self.model.player.pop_messages()
        for m in msgs:
            self._push_log(m)
        if ok:
            self.advance_turn()
        return msgs[0] if msgs else "Nothing happened."

    def drink(self) -> str:
        if not self._can_act():
            return "Game is not active."
        ok = self.model.player.drink()
        msgs = self.model.player.pop_messages()
        for m in msgs:
            self._push_log(m)
        if ok:
            self.advance_turn()
        return msgs[0] if msgs else "Nothing happened."

    def use_medicine(self) -> str:
        if not self._can_act():
            return "Game is not active."
        ok = self.model.player.use_medicine()
        msgs = self.model.player.pop_messages()
        for m in msgs:
            self._push_log(m)
        if ok:
            self.advance_turn()
        return msgs[0] if msgs else "Nothing happened."

    apply_medicine = use_medicine

    def wait_turn(self) -> str:
        """Pass one turn doing nothing."""
        if not self._can_act():
            return "Game is not active."
        self._push_log("⏭️ Waited one turn.")
        self.advance_turn()
        return "Waited."

    wait = wait_turn

    # ------------------------------------------------------------------ #
    # AI Hint / Help                                                       #
    # ------------------------------------------------------------------ #

    def get_ai_hint(self) -> str:
        """
        Ask the AI adviser for a strategic suggestion.
        Uses utility-function based decision making (DecisionEngine) and
        A* pathfinding (astar.py) to compute and display optimal routes.
        """
        advice, target, info = self._decision_engine.suggest_action_and_target(self.model)
        px, py = self.model.player.x, self.model.player.y
        direction_hint = ""

        if target is not None:
            tx, ty = target
            path = self._compute_astar(px, py, tx, ty)

            # If target cell itself is blocked/non-walkable, try closest walkable neighbor
            if path is None and not self.model.is_walkable(tx, ty):
                best_neighbor_path = None
                for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
                    nx, ny = tx + dx, ty + dy
                    if self.model.is_walkable(nx, ny):
                        p = self._compute_astar(px, py, nx, ny)
                        if p is not None and (best_neighbor_path is None or len(p) < len(best_neighbor_path)):
                            best_neighbor_path = p
                path = best_neighbor_path

            if path and len(path) > 0:
                self.model.astar_path = path
                step_count = len(path)
                next_step = path[0]
                dx = next_step[0] - px
                dy = next_step[1] - py
                dir_symbol = {
                    (0, 1): "⬆️ Up",
                    (0, -1): "⬇️ Down",
                    (1, 0): "➡️ Right",
                    (-1, 0): "⬅️ Left",
                }.get((dx, dy), f"({dx},{dy})")
                direction_hint = f" | [A* Route: {step_count} step{'s' if step_count != 1 else ''} → Move {dir_symbol}] (Route marked on map)"
            elif (px, py) == (tx, ty):
                self.model.astar_path = []
                direction_hint = " (Target reached!)"
            else:
                self.model.astar_path = []
                direction_hint = f" | [A*: No walkable path found to ({tx},{ty})]"
        else:
            self.model.astar_path = []

        full_hint = f"{advice}{direction_hint}"
        self._push_log(f"💡 AI Hint: {full_hint}")
        return full_hint

    get_hint = get_ai_hint

    # ------------------------------------------------------------------ #
    # AI Autonomous Simulation (A*)                                       #
    # ------------------------------------------------------------------ #

    def step_simulation(self) -> Dict[str, Any]:
        """
        Execute one autonomous simulation step using A* pathfinding and
        heuristic decision theory.
        """
        if not self._can_act():
            return {"action": "ended", "state": self.model.state}
        result = AISimulator.step(self)
        return result

    def simulate_to_end(self, max_steps: int = 200) -> Dict[str, Any]:
        """
        Run the simulation to completion (victory or defeat) using A* navigation.
        """
        return AISimulator.run_to_end(self, max_steps=max_steps)

    # ------------------------------------------------------------------ #
    # Pause / resume                                                        #
    # ------------------------------------------------------------------ #

    def pause(self):
        if self.model.state == "playing":
            self.model.state = "paused"
            self._push_log("⏸️ Game paused.")

    def resume(self):
        if self.model.state == "paused":
            self.model.state = "playing"
            self._push_log("▶️ Game resumed.")

    def toggle_pause(self):
        if self.model.state == "paused":
            self.resume()
        elif self.model.state == "playing":
            self.pause()

    # ------------------------------------------------------------------ #
    # Restart                                                              #
    # ------------------------------------------------------------------ #

    def restart(self, layout_id: Optional[str] = None, difficulty: Optional[str] = None):
        """Full reset — creates a fresh model instance."""
        lid = layout_id or self.layout_id
        diff = difficulty or self.difficulty
        self.layout_id = lid
        self.difficulty = diff
        self.model = IslandModel(lid, diff, self.seed)
        self._decision_engine = DecisionEngine(self.model)
        self._event_log.clear()
        self._push_log("🔄 New game started.")

    # ------------------------------------------------------------------ #
    # Utility / query                                                      #
    # ------------------------------------------------------------------ #

    def _can_act(self) -> bool:
        return self.model.state == "playing" and self.model.player.is_alive()

    def get_nearby_interactables(self) -> List[WorldObject]:
        p = self.model.player
        return self.model.get_nearby_objects(p.x, p.y, radius=1)

    def get_event_log(self) -> List[str]:
        return list(self._event_log)

    def get_state(self) -> Dict[str, Any]:
        p = self.model.player
        return {
            "game_state":    self.model.state,
            "turn":          self.model.turn,
            "turns_remaining": self.model.turns_remaining,
            "player":        p.status_dict(),
            "mission_stage": self.model.mission_stage,
            "objective":     self.model.mission_objective_text(),
            "storm":         self.model.storm_active,
        }

    # ------------------------------------------------------------------ #
    # Comparison / replay mode                                             #
    # ------------------------------------------------------------------ #

    def run_comparison(
        self,
        alt_layout: Optional[str] = None,
        alt_difficulty: Optional[str] = None,
        alt_seed: Optional[int] = None,
    ) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        """
        Snapshot current stats then simulate a short auto-play with different
        early decisions.

        Returns (current_snapshot, alt_snapshot).
        """
        current_snap = self.model.get_stats_snapshot()

        # Build an alternative model with same params but no tree cuts
        alt = IslandModel(
            alt_layout or self.layout_id,
            alt_difficulty or self.difficulty,
            alt_seed or self.seed,
        )
        # Auto-step 30 turns without cutting any trees
        for _ in range(30):
            if alt.state != "playing":
                break
            # try to move right then up alternately
            import random as rng
            dirs = [(1, 0), (0, 1), (-1, 0), (0, -1)]
            rng.shuffle(dirs)
            for dx, dy in dirs:
                if alt.player.try_move(dx, dy):
                    alt._mark_explored(alt.player.x, alt.player.y)
                    break
            alt.step()

        alt_snap = alt.get_stats_snapshot()
        return current_snap, alt_snap
