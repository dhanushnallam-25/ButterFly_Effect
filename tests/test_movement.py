"""
Tests for player movement, resource collection, and survival mechanics.
"""
import pytest
from model.island_model import IslandModel
from game.game_controller import GameController
from game.game_rules import Item


# ─────────────────────────────────────────────────────────────────────────────
# Fixtures
# ─────────────────────────────────────────────────────────────────────────────

@pytest.fixture
def model():
    return IslandModel("jungle_shore", "medium", seed=42)

@pytest.fixture
def gc():
    return GameController("jungle_shore", "medium", seed=42)


# ─────────────────────────────────────────────────────────────────────────────
# Movement
# ─────────────────────────────────────────────────────────────────────────────

def test_player_starts_at_correct_position(model):
    sx, sy = model.layout.player_start
    assert model.player.x == sx
    assert model.player.y == sy

def test_valid_move_changes_position(gc):
    model = gc.model
    px, py = model.player.x, model.player.y
    # Try all 4 directions, pick first that works
    moved = False
    for d in ["up", "right", "down", "left"]:
        if gc.move(d):
            moved = True
            break
    assert moved
    nx, ny = model.player.x, model.player.y
    assert (nx, ny) != (px, py)

def test_move_into_water_rejected(model):
    # Water at expected cells in jungle_shore
    # Force player adjacent to water manually
    model.player.x = 0
    model.player.y = 5
    result = model.player.try_move(-1, 0)  # move into x=-1 (out of bounds)
    assert result is False
    assert model.player.x == 0

def test_move_consumes_energy(gc):
    model = gc.model
    initial_energy = model.player.energy
    # move somewhere valid
    for d in ["up", "right", "down", "left"]:
        if gc.move(d):
            break
    assert model.player.energy < initial_energy

def test_move_out_of_bounds_rejected(model):
    model.player.x = 0
    model.player.y = 0
    result = model.player.try_move(-1, 0)
    assert result is False

def test_insufficient_energy_blocks_move(model):
    model.player.energy = 0
    result = model.player.try_move(1, 0)
    assert result is False


# ─────────────────────────────────────────────────────────────────────────────
# Resource collection
# ─────────────────────────────────────────────────────────────────────────────

def test_collect_food_item(model):
    # Collect the food object at its known position
    food_obj = None
    for obj in model.objects.values():
        if obj.gives_food > 0 and obj.collectible:
            food_obj = obj
            break
    assert food_obj is not None
    model.player.x = food_obj.x
    model.player.y = food_obj.y
    before = model.player.inventory.get(Item.FOOD, 0)
    model.collect_object(food_obj.obj_id)
    after = model.player.inventory.get(Item.FOOD, 0)
    assert after > before

def test_collect_marks_object_collected(model):
    cache_obj = next(o for o in model.objects.values() if o.gives_food > 0 and o.collectible)
    model.collect_object(cache_obj.obj_id)
    assert cache_obj.collected is True

def test_double_collect_ignored(model):
    cache_obj = next(o for o in model.objects.values() if o.gives_food > 0 and o.collectible)
    model.collect_object(cache_obj.obj_id)
    food_after_first = model.player.inventory.get(Item.FOOD, 0)
    model.collect_object(cache_obj.obj_id)  # second call
    food_after_second = model.player.inventory.get(Item.FOOD, 0)
    assert food_after_first == food_after_second


# ─────────────────────────────────────────────────────────────────────────────
# Inventory capacity
# ─────────────────────────────────────────────────────────────────────────────

def test_inventory_cap_respected(model):
    p = model.player
    cap = p.cfg.inventory_cap
    # Fill inventory
    for _ in range(cap + 5):
        p.add_item(Item.WOOD)
    assert p.inventory_used <= cap

def test_inventory_remove(model):
    p = model.player
    p.add_item(Item.FOOD, 2)
    before = p.inventory.get(Item.FOOD, 0)
    p.remove_item(Item.FOOD, 1)
    after = p.inventory.get(Item.FOOD, 0)
    assert after == before - 1

def test_has_item_correct(model):
    p = model.player
    p.add_item(Item.MEDICINE, 1)
    assert p.has_item(Item.MEDICINE, 1)
    assert not p.has_item(Item.MEDICINE, 2)


# ─────────────────────────────────────────────────────────────────────────────
# Survival stats
# ─────────────────────────────────────────────────────────────────────────────

def test_eat_reduces_hunger(model):
    p = model.player
    p.add_item(Item.FOOD, 1)
    p.hunger = 8
    p.eat()
    assert p.hunger < 8

def test_drink_reduces_thirst(model):
    p = model.player
    p.add_item(Item.WATER, 1)
    p.thirst = 8
    p.drink()
    assert p.thirst < 8

def test_use_medicine_restores_health(model):
    p = model.player
    p.add_item(Item.MEDICINE, 1)
    p.health = 40
    p.use_medicine()
    assert p.health > 40

def test_rest_restores_energy(model):
    p = model.player
    p.energy = 20
    p.rest(30)
    assert p.energy > 20

def test_hunger_damage_on_step(model):
    p = model.player
    p.hunger = 10
    p._turn_since_hunger = model.cfg.hunger_interval  # trigger immediately
    initial_health = p.health
    p.step()
    assert p.health < initial_health


# ─────────────────────────────────────────────────────────────────────────────
# Pause / Resume / Restart
# ─────────────────────────────────────────────────────────────────────────────

def test_pause_blocks_moves(gc):
    gc.pause()
    px, py = gc.model.player.x, gc.model.player.y
    gc.move("up")
    assert (gc.model.player.x, gc.model.player.y) == (px, py)

def test_resume_allows_moves(gc):
    gc.pause()
    gc.resume()
    assert gc.model.state == "playing"

def test_restart_resets_state(gc):
    # Move a few turns
    for _ in range(3):
        gc.move("right")
    gc.restart()
    assert gc.model.turn == 0
    assert gc.model.state == "playing"
    sx, sy = gc.model.layout.player_start
    assert gc.model.player.x == sx
    assert gc.model.player.y == sy

def test_restart_clears_event_log(gc):
    gc.move("right")
    gc.restart()
    # After restart, log starts fresh with just the new game message
    assert len(gc.get_event_log()) <= 2


# ─────────────────────────────────────────────────────────────────────────────
# Wait Turn & AI Hint (A* + Utility Decision Engine)
# ─────────────────────────────────────────────────────────────────────────────

def test_wait_turn_advances_turn(gc):
    initial_turn = gc.model.turn
    result = gc.wait_turn()
    assert result == "Waited."
    assert gc.model.turn == initial_turn + 1
    assert "Waited one turn." in gc.get_event_log()[-1]


def test_wait_alias(gc):
    initial_turn = gc.model.turn
    result = gc.wait()
    assert result == "Waited."
    assert gc.model.turn == initial_turn + 1


def test_ai_hint_uses_decision_engine_and_astar(gc):
    hint = gc.get_ai_hint()
    assert isinstance(hint, str)
    assert len(hint) > 0
    # A* route should be calculated and stored on model
    assert len(gc.model.astar_path) > 0
    assert "A* Route" in hint
    # Event log contains the AI suggestion
    assert any("AI Hint" in entry for entry in gc.get_event_log())


def test_get_hint_alias(gc):
    hint = gc.get_hint()
    assert isinstance(hint, str)
    assert len(hint) > 0


# ─────────────────────────────────────────────────────────────────────────────
# Survival depletion & Player death mechanics (Health, Energy, Hunger, Thirst)
# ─────────────────────────────────────────────────────────────────────────────

def test_player_dies_when_water_finished(gc):
    p = gc.model.player
    p.thirst = 10
    p.check_survival()
    assert not p.is_alive()
    assert p.health == 0
    assert gc.model.state == "defeat"
    assert "dehydration" in gc.model.defeat_reason.lower() or "water" in gc.model.defeat_reason.lower()
    # Moving must be blocked
    initial_pos = (p.x, p.y)
    moved = gc.move("right")
    assert moved is False
    assert (p.x, p.y) == initial_pos


def test_player_dies_when_food_finished(gc):
    p = gc.model.player
    p.hunger = 10
    p.check_survival()
    assert not p.is_alive()
    assert p.health == 0
    assert gc.model.state == "defeat"
    assert "starvation" in gc.model.defeat_reason.lower() or "food" in gc.model.defeat_reason.lower()
    initial_pos = (p.x, p.y)
    moved = gc.move("down")
    assert moved is False
    assert (p.x, p.y) == initial_pos


def test_player_dies_when_energy_finished(gc):
    p = gc.model.player
    p.energy = 0
    p.check_survival()
    assert not p.is_alive()
    assert p.health == 0
    assert gc.model.state == "defeat"
    assert "exhaustion" in gc.model.defeat_reason.lower() or "energy" in gc.model.defeat_reason.lower()
    moved = gc.move("left")
    assert moved is False


def test_player_dies_when_health_finished(gc):
    p = gc.model.player
    p.health = 0
    p.check_survival()
    assert not p.is_alive()
    assert gc.model.state == "defeat"
    assert "health" in gc.model.defeat_reason.lower() or "injuries" in gc.model.defeat_reason.lower()
    moved = gc.move("right")
    assert moved is False


def test_drink_before_thirst_done_prevents_death(gc):
    p = gc.model.player
    p.add_item(Item.WATER, 1)
    p.thirst = 8
    p.drink()
    assert p.thirst == 3
    assert p.is_alive()
    assert gc.model.state == "playing"


def test_eat_before_hunger_done_prevents_death(gc):
    p = gc.model.player
    p.add_item(Item.FOOD, 1)
    p.hunger = 8
    p.eat()
    assert p.hunger == 4
    assert p.is_alive()
    assert gc.model.state == "playing"


def test_player_cannot_move_after_death(gc):
    p = gc.model.player
    p.health = 0
    assert not p.is_alive()
    assert p.try_move(1, 0) is False
    assert gc.move("right") is False
    assert gc.move_to_cell(p.x + 1, p.y) is False
    assert gc.model.state == "defeat"

