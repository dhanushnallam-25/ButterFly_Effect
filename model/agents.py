"""
Mesa Agents for Butterfly Effect: Island Survival.

Classes
-------
PlayerAgent   — the controllable player character.
WildlifeAgent — autonomous wildlife with patrol/flee behaviour.
"""
from __future__ import annotations
import random
from typing import Any, Dict, List, Optional, Tuple

try:
    from mesa import Agent
except ImportError:  # graceful fallback for unit tests without mesa
    class Agent:      # type: ignore
        def __init__(self, unique_id, model):
            self.unique_id = unique_id
            self.model = model
        def step(self): pass

from game.game_rules import DifficultyConfig, Item, ITEM_WEIGHT, MissionStage
from model.world_entities import (
    Terrain, ObjType, WALKABLE_TERRAIN, TERRAIN_ENERGY_COST, WorldObject
)


# ─────────────────────────────────────────────────────────────────────────────
# PlayerAgent
# ─────────────────────────────────────────────────────────────────────────────

class PlayerAgent(Agent):
    """
    The player-controlled character.

    Authoritative game state (health, energy, inventory …) lives here.
    The Mesa model calls step() each game turn, but most state changes
    are triggered by the GameController in response to player input.
    """

    def __init__(self, unique_id: int, model: Any, start: Tuple[int, int], cfg: DifficultyConfig):
        super().__init__(unique_id, model)
        self.x, self.y = start
        self.cfg = cfg

        # survival stats
        self.health:  int = cfg.health_start
        self.energy:  int = cfg.energy_start
        self.hunger:  int = 0   # 0 = full, 10 = starving
        self.thirst:  int = 0   # 0 = hydrated, 10 = dehydrated

        # inventory: {item_key: count}
        self.inventory: Dict[str, int] = {}
        self.inventory_used: int = 0

        # status flags
        self.has_map:     bool = False
        self.has_battery: bool = False
        self.beacon_repaired: bool = False
        self.beacon_activated: bool = False
        self.helped_npc:  bool = False
        self.explored_cave: bool = False

        # internal counters
        self._turn_since_hunger: int = 0
        self._turn_since_thirst: int = 0

        # message queue (read and cleared by UI each render)
        self.messages: List[str] = []

    # ---------------------------------------------------------------------- #
    # Mesa step — called once per game turn                                   #
    # ---------------------------------------------------------------------- #

    def step(self):
        """Passive per-turn effects: hunger, thirst, low-energy damage."""
        self._turn_since_hunger += 1
        self._turn_since_thirst += 1

        if self._turn_since_hunger >= self.cfg.hunger_interval:
            self._turn_since_hunger = 0
            self.hunger = min(10, self.hunger + 1)
            if self.hunger >= 7:
                dmg = 5 if self.hunger >= 10 else 2
                self.health = max(0, self.health - dmg)
                self.messages.append(f"⚠️ Starvation! -{dmg} HP (hunger {self.hunger}/10)")
            else:
                self.messages.append(f"🍽️ Feeling hungry ({self.hunger}/10)")

        if self._turn_since_thirst >= self.cfg.thirst_interval:
            self._turn_since_thirst = 0
            self.thirst = min(10, self.thirst + 1)
            if self.thirst >= 7:
                dmg = 6 if self.thirst >= 10 else 3
                self.health = max(0, self.health - dmg)
                self.messages.append(f"⚠️ Dehydration! -{dmg} HP (thirst {self.thirst}/10)")
            else:
                self.messages.append(f"💧 Feeling thirsty ({self.thirst}/10)")

        if self.energy <= 10:
            self.health = max(0, self.health - 2)
            self.messages.append("😓 Exhausted! -2 HP")

    # ---------------------------------------------------------------------- #
    # Movement                                                                 #
    # ---------------------------------------------------------------------- #

    def try_move(self, dx: int, dy: int) -> bool:
        """
        Attempt to move by (dx, dy).  Returns True on success.
        """
        nx, ny = self.x + dx, self.y + dy
        if not self._in_bounds(nx, ny):
            self.messages.append("🚫 Can't move there (boundary).")
            return False

        terrain = self.model.get_terrain(nx, ny)
        if not WALKABLE_TERRAIN.get(terrain, False):
            self.messages.append(f"🚫 Impassable terrain ({terrain}).")
            return False

        # check for blocking world objects (rocks, intact trees)
        if self.model.has_blocking_object(nx, ny):
            self.messages.append("🚫 Something is blocking the way.")
            return False

        cost = TERRAIN_ENERGY_COST.get(terrain, 1.0) * self.cfg.energy_per_move_base
        if self.energy < cost:
            self.messages.append("😴 Not enough energy to move.")
            return False

        # move
        old_pos = (self.x, self.y)
        self.x, self.y = nx, ny
        self.energy = max(0, self.energy - int(cost))

        # hazard check
        if self.model.has_hazard(nx, ny):
            dmg = self.cfg.hazard_damage
            self.health = max(0, self.health - dmg)
            self.messages.append(f"⚠️ Hazardous area! -{dmg} HP")

        return True

    # ---------------------------------------------------------------------- #
    # Inventory helpers                                                        #
    # ---------------------------------------------------------------------- #

    def add_item(self, item_key: str, count: int = 1) -> bool:
        weight = ITEM_WEIGHT.get(item_key, 1) * count
        if self.inventory_used + weight > self.cfg.inventory_cap:
            self.messages.append(f"🎒 Inventory full! Cannot pick up {item_key}.")
            return False
        self.inventory[item_key] = self.inventory.get(item_key, 0) + count
        self.inventory_used += weight
        return True

    def remove_item(self, item_key: str, count: int = 1) -> bool:
        if self.inventory.get(item_key, 0) < count:
            return False
        self.inventory[item_key] -= count
        if self.inventory[item_key] == 0:
            del self.inventory[item_key]
        self.inventory_used = max(0, self.inventory_used - ITEM_WEIGHT.get(item_key, 1) * count)
        return True

    def has_item(self, item_key: str, count: int = 1) -> bool:
        return self.inventory.get(item_key, 0) >= count

    # ---------------------------------------------------------------------- #
    # Survival resource helpers                                                #
    # ---------------------------------------------------------------------- #

    def eat(self) -> bool:
        if self.has_item(Item.FOOD):
            self.remove_item(Item.FOOD)
            self.hunger = max(0, self.hunger - 4)
            self.health = min(self.cfg.health_start, self.health + 5)
            self.messages.append("🍖 Ate food. Hunger reduced, +5 HP.")
            return True
        self.messages.append("No food in inventory.")
        return False

    def drink(self) -> bool:
        if self.has_item(Item.WATER):
            self.remove_item(Item.WATER)
            self.thirst = max(0, self.thirst - 5)
            self.health = min(self.cfg.health_start, self.health + 3)
            self.messages.append("💧 Drank water. Thirst reduced, +3 HP.")
            return True
        self.messages.append("No water in inventory.")
        return False

    def use_medicine(self) -> bool:
        if self.has_item(Item.MEDICINE):
            self.remove_item(Item.MEDICINE)
            self.health = min(self.cfg.health_start, self.health + 30)
            self.messages.append("💊 Used medicine. +30 HP.")
            return True
        self.messages.append("No medicine in inventory.")
        return False

    def rest(self, energy_restore: int):
        restored = min(energy_restore, self.cfg.energy_start - self.energy)
        self.energy += restored
        self.messages.append(f"😴 Rested. +{restored} energy.")

    # ---------------------------------------------------------------------- #
    # Status                                                                   #
    # ---------------------------------------------------------------------- #

    def is_alive(self) -> bool:
        return self.health > 0

    def status_dict(self) -> Dict[str, Any]:
        return {
            "pos":      (self.x, self.y),
            "health":   self.health,
            "energy":   self.energy,
            "hunger":   self.hunger,
            "thirst":   self.thirst,
            "inventory": dict(self.inventory),
            "inv_used":  self.inventory_used,
            "inv_cap":   self.cfg.inventory_cap,
            "has_map":   self.has_map,
            "has_battery": self.has_battery,
            "beacon_repaired": self.beacon_repaired,
            "beacon_activated": self.beacon_activated,
        }

    def _in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.model.width and 0 <= y < self.model.height

    def pop_messages(self) -> List[str]:
        msgs = list(self.messages)
        self.messages.clear()
        return msgs


# ─────────────────────────────────────────────────────────────────────────────
# WildlifeAgent
# ─────────────────────────────────────────────────────────────────────────────

class WildlifeAgent(Agent):
    """
    Simple autonomous wildlife agent.

    Behaviour
    ---------
    - PATROL : moves randomly within patrol_range of home position.
    - FLEEING: moves away from the player if disturbed.
    - AGGRESSIVE: moves toward the player (triggered by certain actions).
    - GONE   : removed from the game world.
    """

    PATROL     = "patrol"
    FLEEING    = "fleeing"
    AGGRESSIVE = "aggressive"
    GONE       = "gone"

    def __init__(
        self,
        unique_id: int,
        model: Any,
        x: int,
        y: int,
        patrol_range: int = 3,
        name: str = "Animal",
    ):
        super().__init__(unique_id, model)
        self.x = x
        self.y = y
        self.home_x = x
        self.home_y = y
        self.patrol_range = patrol_range
        self.name = name
        self.state = self.PATROL
        self.disturbed: bool = False
        self.disturb_turns: int = 0

    def disturb(self, aggressive: bool = False):
        self.disturbed = True
        self.disturb_turns = 0
        self.state = self.AGGRESSIVE if aggressive else self.FLEEING

    def step(self):
        if self.state == self.GONE:
            return

        player = self.model.player
        px, py = player.x, player.y
        dist = abs(self.x - px) + abs(self.y - py)

        if self.state == self.PATROL:
            self._patrol_move()

        elif self.state == self.FLEEING:
            self._flee_from(px, py)
            self.disturb_turns += 1
            if self.disturb_turns > 8:
                self.state = self.PATROL
                self.disturbed = False

        elif self.state == self.AGGRESSIVE:
            if dist <= 1:
                # attack player
                self.model.player.health = max(0, self.model.player.health - 8)
                self.model.player.messages.append(f"🦊 {self.name} attacked you! -8 HP")
                # back off
                self.state = self.FLEEING
                self.disturb_turns = 0
            else:
                self._move_toward(px, py)

    # ---------------------------------------------------------------------- #
    # Movement helpers                                                         #
    # ---------------------------------------------------------------------- #

    def _patrol_move(self):
        dirs = [(1, 0), (-1, 0), (0, 1), (0, -1), (0, 0)]  # 0,0 = stay
        random.shuffle(dirs)
        for dx, dy in dirs:
            nx, ny = self.x + dx, self.y + dy
            if not self.model._in_bounds(nx, ny):
                continue
            if abs(nx - self.home_x) > self.patrol_range:
                continue
            if abs(ny - self.home_y) > self.patrol_range:
                continue
            terrain = self.model.get_terrain(nx, ny)
            if WALKABLE_TERRAIN.get(terrain, False):
                self.x, self.y = nx, ny
                return

    def _flee_from(self, px: int, py: int):
        best = None
        best_dist = abs(self.x - px) + abs(self.y - py)
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            nx, ny = self.x + dx, self.y + dy
            if not self.model._in_bounds(nx, ny):
                continue
            if not WALKABLE_TERRAIN.get(self.model.get_terrain(nx, ny), False):
                continue
            d = abs(nx - px) + abs(ny - py)
            if d > best_dist:
                best_dist = d
                best = (nx, ny)
        if best:
            self.x, self.y = best

    def _move_toward(self, px: int, py: int):
        best = None
        best_dist = abs(self.x - px) + abs(self.y - py)
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            nx, ny = self.x + dx, self.y + dy
            if not self.model._in_bounds(nx, ny):
                continue
            if not WALKABLE_TERRAIN.get(self.model.get_terrain(nx, ny), False):
                continue
            d = abs(nx - px) + abs(ny - py)
            if d < best_dist:
                best_dist = d
                best = (nx, ny)
        if best:
            self.x, self.y = best
