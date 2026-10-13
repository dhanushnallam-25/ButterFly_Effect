"""
Unit tests for AISimulator and autonomous A* game simulation.
"""
import pytest
from game.game_controller import GameController
from ai.simulation import AISimulator
from model.world_entities import get_all_layout_ids


def test_simulation_single_step():
    gc = GameController(layout_id="jungle_shore", difficulty="medium", seed=42)
    assert gc.model.state == "playing"
    initial_turn = gc.model.turn
    
    result = gc.step_simulation()
    assert result is not None
    assert "action" in result
    assert gc.model.turn > initial_turn
    assert gc.model.state in ("playing", "victory")


def test_simulation_astar_path_generated():
    gc = GameController(layout_id="jungle_shore", difficulty="easy", seed=42)
    # Step simulation until a movement occurs
    for _ in range(10):
        if gc.model.state != "playing":
            break
        res = gc.step_simulation()
        if res.get("action") == "move":
            # An A* path must have been computed
            assert gc.model.astar_path is not None
            break


@pytest.mark.parametrize("layout_id", ["jungle_shore", "rocky_highlands", "delta_marshlands"])
def test_simulation_wins_all_layouts_medium(layout_id):
    gc = GameController(layout_id=layout_id, difficulty="medium", seed=42)
    outcome = gc.simulate_to_end(max_steps=150)
    assert outcome["final_state"] == "victory", f"Simulation failed on {layout_id} medium: {gc.model.defeat_reason}"
    assert gc.model.player.health > 0
    assert gc.model.turns_remaining > 0


def test_simulation_wins_hard_mode():
    gc = GameController(layout_id="jungle_shore", difficulty="hard", seed=42)
    outcome = gc.simulate_to_end(max_steps=150)
    assert outcome["final_state"] == "victory"
    assert gc.model.player.health > 0
