"""
Tests for mission progression and win/lose conditions.
"""
import pytest
from model.island_model import IslandModel
from game.game_controller import GameController
from game.game_rules import MissionStage, Item


# ─────────────────────────────────────────────────────────────────────────────
# Fixtures
# ─────────────────────────────────────────────────────────────────────────────

@pytest.fixture
def gc():
    return GameController("jungle_shore", "medium", seed=42)

@pytest.fixture
def model():
    return IslandModel("jungle_shore", "medium", seed=42)


# ─────────────────────────────────────────────────────────────────────────────
# Initial mission state
# ─────────────────────────────────────────────────────────────────────────────

def test_initial_mission_stage(model):
    assert model.mission_stage == MissionStage.EXPLORE

def test_initial_state_playing(model):
    assert model.state == "playing"

def test_player_alive_at_start(model):
    assert model.player.is_alive()

def test_turns_remaining_at_start(model):
    assert model.turns_remaining == model.cfg.mission_turns


# ─────────────────────────────────────────────────────────────────────────────
# Stage progression
# ─────────────────────────────────────────────────────────────────────────────

def test_stage_advances_after_camp_visit(model):
    model.visited_camp = True
    model.explored = set((x, y) for x in range(10) for y in range(10))
    model._check_mission_progress()
    assert model.mission_stage in (MissionStage.FIND_CAMP, MissionStage.COLLECT_BATTERY)

def test_battery_stage_after_battery_found(model):
    model.visited_camp = True
    model.mission_stage = MissionStage.FIND_CAMP
    model._check_mission_progress()
    model.mission_stage = MissionStage.COLLECT_BATTERY
    model.player.has_battery = True
    model._check_mission_progress()
    assert model.mission_stage == MissionStage.REPAIR_BEACON

def test_repair_stage_after_battery(model):
    model.mission_stage = MissionStage.COLLECT_BATTERY
    model.player.has_battery = True
    model._check_mission_progress()
    assert model.mission_stage == MissionStage.REPAIR_BEACON

def test_activate_stage_after_repair(model):
    model.mission_stage = MissionStage.REPAIR_BEACON
    model.player.beacon_repaired = True
    model._check_mission_progress()
    assert model.mission_stage == MissionStage.ACTIVATE_BEACON


# ─────────────────────────────────────────────────────────────────────────────
# Victory condition
# ─────────────────────────────────────────────────────────────────────────────

def test_victory_on_beacon_activate(model):
    model.player.has_battery = True
    model.player.beacon_repaired = True
    model.player.beacon_activated = True
    model._victory()
    assert model.state == "victory"

def test_beacon_repair_requires_wood(gc):
    gc.model.player.has_battery = True
    gc.model.player.beacon_repaired = False
    # Make sure player has no wood
    gc.model.player.inventory.pop(Item.WOOD, None)
    gc.model.player.inventory_used = 0
    # Try interacting with beacon
    beacon = next(o for o in gc.model.objects.values() if o.obj_type == "radio_beacon")
    gc.model.player.x = beacon.x
    gc.model.player.y = beacon.y
    result = gc.interact(beacon.obj_id)
    assert "wood" in result.lower() or "repair" in result.lower() or "need" in result.lower()

def test_beacon_repair_succeeds_with_wood_and_battery(gc):
    model = gc.model
    p = model.player
    p.has_battery = True
    p.beacon_repaired = False
    p.add_item(Item.WOOD, 2)
    beacon = next(o for o in model.objects.values() if o.obj_type == "radio_beacon")
    p.x, p.y = beacon.x, beacon.y
    gc.interact(beacon.obj_id)
    assert p.beacon_repaired or model.state == "victory"


# ─────────────────────────────────────────────────────────────────────────────
# Defeat conditions
# ─────────────────────────────────────────────────────────────────────────────

def test_defeat_on_zero_health(model):
    model.player.health = 0
    model.step()
    assert model.state == "defeat"

def test_defeat_on_time_out(model):
    model.turns_remaining = 1
    model.step()
    assert model.state == "defeat"
    assert "time" in model.defeat_reason.lower() or "turn" in model.defeat_reason.lower()

def test_defeat_reason_set(model):
    model.player.health = 0
    model.step()
    assert len(model.defeat_reason) > 0


# ─────────────────────────────────────────────────────────────────────────────
# Restart / fresh state
# ─────────────────────────────────────────────────────────────────────────────

def test_restart_clears_consequences(gc):
    # Record a decision
    gc.model.consequences.record_decision(1, (0, 0), "act", "d", "r")
    assert len(gc.model.consequences.get_all_decisions()) > 0
    gc.restart()
    assert len(gc.model.consequences.get_all_decisions()) == 0

def test_restart_resets_mission(gc):
    gc.model.mission_stage = MissionStage.ACTIVATE_BEACON
    gc.restart()
    assert gc.model.mission_stage == MissionStage.EXPLORE

def test_restart_player_full_health(gc):
    gc.model.player.health = 10
    gc.restart()
    assert gc.model.player.health == gc.model.cfg.health_start


# ─────────────────────────────────────────────────────────────────────────────
# Difficulty affects rules
# ─────────────────────────────────────────────────────────────────────────────

def test_easy_more_turns():
    easy  = IslandModel("jungle_shore", "easy",   seed=42)
    hard  = IslandModel("jungle_shore", "hard",   seed=42)
    assert easy.cfg.mission_turns > hard.cfg.mission_turns

def test_hard_less_food():
    easy = IslandModel("jungle_shore", "easy", seed=42)
    hard = IslandModel("jungle_shore", "hard", seed=42)
    assert easy.cfg.food_start > hard.cfg.food_start

def test_all_layouts_loadable():
    for lid in ["jungle_shore", "rocky_highlands", "delta_marshlands"]:
        m = IslandModel(lid, "medium", seed=1)
        assert m.width > 0
        assert m.height > 0
        assert m.player is not None
