"""
Simulation Engine — Automated AI Game Runner using A* Pathfinding.

This module autonomously drives the player agent through the entire survival
scenario from start to VICTORY. It combines heuristic priority scheduling with
optimal A* graph search to navigate terrain, manage vital stats, gather mission
components (battery & wood), and repair/activate the radio beacon.
"""
from __future__ import annotations
from typing import Any, Dict, List, Optional, Tuple, TYPE_CHECKING

if TYPE_CHECKING:
    from game.game_controller import GameController

from game.game_rules import Item, MissionStage
from model.world_entities import ObjType
from ai.astar import astar


class AISimulator:
    """
    Autonomous AI agent runner using A* pathfinding.
    """

    @staticmethod
    def get_best_adjacent_cell(model, tx: int, ty: int) -> Tuple[Optional[Tuple[int, int]], Optional[List[Tuple[int, int]]]]:
        """
        Find a walkable cell at or adjacent to (tx, ty) with the shortest A* path.
        """
        px, py = model.player.x, model.player.y
        candidates = []
        if model.is_walkable(tx, ty):
            candidates.append((tx, ty))
        for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)]:
            nx, ny = tx + dx, ty + dy
            if model.is_walkable(nx, ny):
                candidates.append((nx, ny))

        valid = []
        for cx, cy in candidates:
            path = astar((px, py), (cx, cy), model.width, model.height, model.is_walkable)
            if path is not None:
                valid.append((len(path), (cx, cy), path))

        if valid:
            valid.sort(key=lambda item: item[0])
            return valid[0][1], valid[0][2]
        return None, None

    @classmethod
    def step(cls, gc: "GameController") -> Dict[str, Any]:
        """
        Execute one intelligent simulation step using A* pathfinding.
        Returns a dict summarizing the action taken.
        """
        model = gc.model
        player = model.player

        if model.state != "playing" or not player.is_alive():
            if not player.is_alive() and model.state == "playing":
                model._defeat(player.death_cause())
            return {"action": "ended", "state": model.state}

        # 1. Critical Survival Maintenance (use consumables in inventory)
        if player.health < 35 and player.has_item(Item.MEDICINE):
            msg = gc.apply_medicine()
            return {"action": "medicine", "msg": msg}
        if player.thirst >= 6 and player.has_item(Item.WATER):
            msg = gc.drink()
            return {"action": "drink", "msg": msg}
        if player.hunger >= 6 and player.has_item(Item.FOOD):
            msg = gc.eat()
            return {"action": "eat", "msg": msg}

        # Make room for wood & battery if inventory capacity is constrained
        needed_slots = (0 if player.has_battery else 1) + max(0, 2 - player.inventory.get(Item.WOOD, 0))
        free_slots = player.cfg.inventory_cap - player.inventory_used
        if free_slots < needed_slots:
            if player.has_item(Item.WATER):
                return {"action": "make_room_drink", "msg": gc.drink()}
            if player.has_item(Item.FOOD):
                return {"action": "make_room_eat", "msg": gc.eat()}

        # 2. Check nearby objects for immediate interaction
        nearby = gc.get_nearby_interactables()

        # Priority A: Radio Beacon activation or repair
        for obj in nearby:
            if obj.obj_type == ObjType.RADIO_BEACON:
                if player.beacon_repaired and player.has_battery:
                    msg = gc.interact(obj.obj_id)
                    return {"action": "beacon_activate", "msg": msg}
                if not player.beacon_repaired and player.has_battery and player.has_item(Item.WOOD, 2):
                    msg = gc.interact(obj.obj_id)
                    return {"action": "beacon_repair", "msg": msg}

        # Priority B: Cave / Battery retrieval
        if not player.has_battery:
            for obj in nearby:
                if obj.obj_type == ObjType.CAVE:
                    msg = gc.interact(obj.obj_id)
                    return {"action": "cave_enter", "msg": msg}
                if obj.obj_type == ObjType.BATTERY:
                    msg = gc.interact(obj.obj_id)
                    return {"action": "battery_pickup", "msg": msg}

        # Priority C: Camp if not yet visited or critically low energy
        ready_to_win = player.has_battery and player.inventory.get(Item.WOOD, 0) >= 2
        if not model.visited_camp or (player.energy < 20 and not ready_to_win):
            for obj in nearby:
                if obj.obj_type == ObjType.CAMP:
                    msg = gc.interact(obj.obj_id)
                    return {"action": "camp_rest", "msg": msg}

        # Priority D: Wood collection if player has < 2 wood
        if player.inventory.get(Item.WOOD, 0) < 2:
            for obj in nearby:
                if obj.obj_type == ObjType.WOOD_PILE:
                    msg = gc.interact(obj.obj_id)
                    return {"action": "wood_pile", "msg": msg}
            if player.energy >= 15:
                for obj in nearby:
                    if obj.obj_type == ObjType.TREE:
                        msg = gc.interact(obj.obj_id)
                        return {"action": "cut_tree", "msg": msg}

        # Priority E: Convenient resource collection if surplus inventory space
        for obj in nearby:
            if obj.obj_type in (ObjType.SUPPLY_CACHE, ObjType.FOOD_ITEM, ObjType.WATER_SOURCE, ObjType.MEDICINE):
                if free_slots >= needed_slots + 2:
                    msg = gc.interact(obj.obj_id)
                    return {"action": "collect_resource", "msg": msg}

        # 3. Determine Strategic Target Coordinates
        target: Optional[Tuple[int, int]] = None

        if ready_to_win:
            target = model.layout.radio_beacon_pos
        else:
            if player.energy < 15:
                camps = [o for o in model.objects.values() if o.active and o.obj_type == ObjType.CAMP]
                if camps:
                    camps.sort(key=lambda o: abs(o.x - player.x) + abs(o.y - player.y))
                    target = (camps[0].x, camps[0].y)

            elif player.thirst >= 8 and not player.has_item(Item.WATER):
                w = [o for o in model.objects.values() if o.active and not o.collected and o.obj_type in (ObjType.WATER_SOURCE, ObjType.SUPPLY_CACHE)]
                if w:
                    w.sort(key=lambda o: abs(o.x - player.x) + abs(o.y - player.y))
                    target = (w[0].x, w[0].y)

            elif player.hunger >= 8 and not player.has_item(Item.FOOD):
                f = [o for o in model.objects.values() if o.active and not o.collected and o.obj_type in (ObjType.FOOD_ITEM, ObjType.SUPPLY_CACHE)]
                if f:
                    f.sort(key=lambda o: abs(o.x - player.x) + abs(o.y - player.y))
                    target = (f[0].x, f[0].y)

            if target is None:
                if not model.visited_camp:
                    camps = [o for o in model.objects.values() if o.active and o.obj_type == ObjType.CAMP]
                    if camps:
                        target = (camps[0].x, camps[0].y)

                elif not player.has_battery:
                    caves = [o for o in model.objects.values() if o.active and o.obj_type in (ObjType.CAVE, ObjType.BATTERY) and not o.collected]
                    if caves:
                        caves.sort(key=lambda o: abs(o.x - player.x) + abs(o.y - player.y))
                        target = (caves[0].x, caves[0].y)

                elif player.inventory.get(Item.WOOD, 0) < 2:
                    piles = [o for o in model.objects.values() if o.active and not o.collected and o.obj_type == ObjType.WOOD_PILE]
                    if piles:
                        target = (piles[0].x, piles[0].y)
                    else:
                        trees = [o for o in model.objects.values() if o.active and not o.collected and o.obj_type == ObjType.TREE]
                        if trees:
                            trees.sort(key=lambda o: abs(o.x - player.x) + abs(o.y - player.y))
                            target = (trees[0].x, trees[0].y)

                else:
                    target = model.layout.radio_beacon_pos

        if target is None:
            target = model.layout.radio_beacon_pos

        px, py = player.x, player.y

        # If already adjacent to target, interact directly
        if abs(target[0] - px) <= 1 and abs(target[1] - py) <= 1:
            objs_at = model.get_objects_at(target[0], target[1])
            if objs_at:
                msg = gc.interact(objs_at[0].obj_id)
                return {"action": "interact_at_target", "msg": msg}

        # 4. Compute A* path to target
        dest, path = cls.get_best_adjacent_cell(model, target[0], target[1])
        if not path or len(path) == 0:
            msg = gc.wait_turn()
            return {"action": "wait", "msg": msg}

        # Highlight A* route on the map
        gc.model.astar_path = list(path)
        next_step = path[0]
        ok = gc.move_to_cell(next_step[0], next_step[1])
        return {"action": "move", "to": next_step, "success": ok}

    @classmethod
    def run_to_end(cls, gc: "GameController", max_steps: int = 200) -> Dict[str, Any]:
        """
        Run simulation continuously until victory, defeat, or max_steps reached.
        """
        step_count = 0
        actions = []
        while gc.model.state == "playing" and step_count < max_steps:
            res = cls.step(gc)
            actions.append(res)
            step_count += 1

        return {
            "final_state": gc.model.state,
            "steps": step_count,
            "turns_remaining": gc.model.turns_remaining,
            "health": gc.model.player.health,
            "actions": actions,
        }
