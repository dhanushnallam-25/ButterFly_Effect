"""
Tests for the Butterfly Effect consequence engine.
"""
import pytest
from game.consequence_engine import ConsequenceEngine, DecisionRecord, ScheduledEvent


# ─────────────────────────────────────────────────────────────────────────────
# Fixtures
# ─────────────────────────────────────────────────────────────────────────────

@pytest.fixture
def engine():
    return ConsequenceEngine()


# ─────────────────────────────────────────────────────────────────────────────
# Decision recording
# ─────────────────────────────────────────────────────────────────────────────

def test_record_decision_returns_id(engine):
    did = engine.record_decision(
        turn=1, player_pos=(3, 4), action="cut_tree",
        description="Cut old oak", immediate_result="Got 2 wood"
    )
    assert did is not None
    assert len(did) > 0

def test_recorded_decision_stored(engine):
    did = engine.record_decision(
        turn=5, player_pos=(2, 2), action="help_npc",
        description="Helped explorer", immediate_result="Used 1 medicine"
    )
    decisions = engine.get_all_decisions()
    assert any(d.decision_id == did for d in decisions)

def test_decision_fields_correct(engine):
    did = engine.record_decision(
        turn=3, player_pos=(1, 1), action="collect_supply",
        description="Found food cache", immediate_result="+2 food"
    )
    dec = next(d for d in engine.get_all_decisions() if d.decision_id == did)
    assert dec.turn == 3
    assert dec.action == "collect_supply"
    assert dec.player_pos == (1, 1)


# ─────────────────────────────────────────────────────────────────────────────
# Event scheduling
# ─────────────────────────────────────────────────────────────────────────────

def test_schedule_event_returns_id(engine):
    did = engine.record_decision(1, (0, 0), "cut_tree", "desc", "result")
    eid = engine.schedule_event(
        source_decision_id=did,
        trigger_turn=10,
        description="Storm hits",
        effect_key="create_hazard",
        effect_params={"x": 3, "y": 4},
        causal_text="You cut the tree, now storm hits",
    )
    assert eid is not None

def test_event_linked_to_decision(engine):
    did = engine.record_decision(1, (0, 0), "cut_tree", "d", "r")
    eid = engine.schedule_event(did, 10, "Storm", "create_hazard", {}, "causal")
    dec = next(d for d in engine.get_all_decisions() if d.decision_id == did)
    assert eid in dec.scheduled_event_ids


# ─────────────────────────────────────────────────────────────────────────────
# Event firing
# ─────────────────────────────────────────────────────────────────────────────

def test_event_fires_at_trigger_turn(engine):
    did = engine.record_decision(1, (0, 0), "act", "d", "r")
    eid = engine.schedule_event(did, 10, "desc", "key", {}, "causal")

    # Should not fire at turn 9
    fired = engine.tick(9, None)
    assert not any(e.event_id == eid for e in fired)

    # Should fire at turn 10
    fired = engine.tick(10, None)
    assert any(e.event_id == eid for e in fired)

def test_event_does_not_fire_twice(engine):
    did = engine.record_decision(1, (0, 0), "act", "d", "r")
    eid = engine.schedule_event(did, 5, "desc", "key", {}, "causal")

    engine.tick(5, None)
    fired_again = engine.tick(6, None)
    assert not any(e.event_id == eid for e in fired_again)

def test_event_fires_after_trigger_turn(engine):
    """Event should fire at or after trigger turn."""
    did = engine.record_decision(1, (0, 0), "act", "d", "r")
    eid = engine.schedule_event(did, 5, "desc", "key", {}, "causal")
    fired = engine.tick(8, None)   # past trigger turn, not yet fired
    assert any(e.event_id == eid for e in fired)


# ─────────────────────────────────────────────────────────────────────────────
# Condition-based cancellation
# ─────────────────────────────────────────────────────────────────────────────

def test_event_cancelled_when_condition_false(engine):
    did = engine.record_decision(1, (0, 0), "act", "d", "r")
    eid = engine.schedule_event(
        did, 5, "desc", "key", {}, "causal",
        condition=lambda state: False   # always fails
    )
    fired = engine.tick(5, None)
    assert not any(e.event_id == eid for e in fired)
    # Event should be marked cancelled
    pending = engine.get_pending_events()
    assert not any(e.event_id == eid for e in pending)

def test_event_fires_when_condition_true(engine):
    did = engine.record_decision(1, (0, 0), "act", "d", "r")
    eid = engine.schedule_event(
        did, 5, "desc", "key", {}, "causal",
        condition=lambda state: True
    )
    fired = engine.tick(5, None)
    assert any(e.event_id == eid for e in fired)


# ─────────────────────────────────────────────────────────────────────────────
# Manual cancellation
# ─────────────────────────────────────────────────────────────────────────────

def test_manual_cancel_event(engine):
    did = engine.record_decision(1, (0, 0), "act", "d", "r")
    eid = engine.schedule_event(did, 10, "desc", "key", {}, "causal")
    result = engine.cancel_event(eid)
    assert result is True
    fired = engine.tick(10, None)
    assert not any(e.event_id == eid for e in fired)

def test_cancel_nonexistent_event(engine):
    result = engine.cancel_event("fake_id_xyz")
    assert result is False


# ─────────────────────────────────────────────────────────────────────────────
# Reset
# ─────────────────────────────────────────────────────────────────────────────

def test_reset_clears_all(engine):
    did = engine.record_decision(1, (0, 0), "act", "d", "r")
    engine.schedule_event(did, 5, "desc", "key", {}, "causal")
    engine.tick(5, None)

    engine.reset()
    assert len(engine.get_all_decisions()) == 0
    assert len(engine.get_pending_events()) == 0
    assert len(engine.get_fired_events()) == 0


# ─────────────────────────────────────────────────────────────────────────────
# Decision summary
# ─────────────────────────────────────────────────────────────────────────────

def test_decision_summary_structure(engine):
    did = engine.record_decision(2, (1, 2), "cut_tree", "Cut pine", "+1 wood")
    engine.schedule_event(did, 12, "Storm hits", "create_hazard", {}, "causal")
    summary = engine.decision_summary()
    assert len(summary) == 1
    assert summary[0]["action"] == "Cut Tree"
    assert len(summary[0]["events"]) == 1


# ─────────────────────────────────────────────────────────────────────────────
# Integration: tree-cut consequence chain
# ─────────────────────────────────────────────────────────────────────────────

def test_tree_cut_chain_integration(engine):
    """Simulate the full cut-tree → storm consequence chain."""
    did = engine.record_decision(
        turn=3, player_pos=(5, 8), action="cut_tree",
        description="Cut old oak near eastern clearing",
        immediate_result="Gained 2 wood",
    )
    eid = engine.schedule_event(
        source_decision_id=did,
        trigger_turn=15,
        description="Storm hits the cleared area",
        effect_key="create_hazard",
        effect_params={"x": 5, "y": 8, "radius": 1, "storm": True},
        causal_text="You cut the tree — the storm hits the exposed clearing!",
    )

    # Not fired before turn 15
    assert len(engine.tick(10, None)) == 0

    # Fires exactly at 15
    fired = engine.tick(15, None)
    assert len(fired) == 1
    assert fired[0].event_id == eid
    assert fired[0].effect_key == "create_hazard"
    assert fired[0].effect_params["x"] == 5

    # Source decision references the event
    chain = engine.get_decision_chain(did)
    assert len(chain) == 2
    assert chain[0].node_type == "decision"
    assert chain[1].node_type == "consequence"
