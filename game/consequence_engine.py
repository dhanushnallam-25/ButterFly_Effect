"""
Consequence Engine — tracks player decisions and fires their delayed effects.

Architecture
------------
- DecisionRecord : immutable snapshot of a player decision.
- ScheduledEvent  : a future event tied to a past decision.
- ConsequenceEngine : stores records, ticks events, and fires callbacks.
"""
from __future__ import annotations
import uuid
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Tuple


# ─────────────────────────────────────────────────────────────────────────────
# Decision Record
# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class DecisionRecord:
    """Immutable snapshot of one player decision."""
    decision_id: str
    turn: int
    player_pos: Tuple[int, int]
    action: str                    # e.g. "cut_tree", "help_npc"
    description: str               # human-readable
    immediate_result: str          # what happened right away
    location_name: str = ""
    scheduled_event_ids: List[str] = field(default_factory=list)


# ─────────────────────────────────────────────────────────────────────────────
# Scheduled Event
# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class ScheduledEvent:
    """A future consequence tied to a past decision."""
    event_id: str
    source_decision_id: str
    trigger_turn: int              # fire when game_turn >= trigger_turn
    description: str               # what the player sees when it fires
    effect_key: str                # internal identifier for the effect
    effect_params: Dict[str, Any]  # parameters passed to the effect handler
    causal_text: str               # attribution message shown to player
    fired: bool = False
    cancelled: bool = False

    # optional: condition that must still hold at fire time
    # Callable[[model_state], bool]
    condition: Optional[Callable] = field(default=None, repr=False)


# ─────────────────────────────────────────────────────────────────────────────
# Butterfly Effect Chain Node (for visualization)
# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class ChainNode:
    """One step in the Butterfly Effect visualization chain."""
    label: str
    detail: str
    node_type: str  # "decision" | "consequence" | "environment" | "challenge"


# ─────────────────────────────────────────────────────────────────────────────
# Consequence Engine
# ─────────────────────────────────────────────────────────────────────────────

class ConsequenceEngine:
    """
    Tracks decisions, schedules delayed events, and fires them when due.

    Usage
    -----
    engine = ConsequenceEngine()
    engine.record_decision(...)
    engine.schedule_event(...)

    # each game turn:
    fired = engine.tick(current_turn, model_state)
    for event in fired:
        apply_effect(event.effect_key, event.effect_params)
    """

    def __init__(self):
        self._decisions: Dict[str, DecisionRecord] = {}
        self._events: Dict[str, ScheduledEvent] = {}
        self._fired_log: List[ScheduledEvent] = []   # all events that fired

    # ---------------------------------------------------------------------- #
    # Public API                                                               #
    # ---------------------------------------------------------------------- #

    def record_decision(
        self,
        turn: int,
        player_pos: Tuple[int, int],
        action: str,
        description: str,
        immediate_result: str,
        location_name: str = "",
        decision_id: Optional[str] = None,
    ) -> str:
        """Record a player decision and return its ID."""
        did = decision_id or f"dec_{uuid.uuid4().hex[:8]}"
        rec = DecisionRecord(
            decision_id=did,
            turn=turn,
            player_pos=player_pos,
            action=action,
            description=description,
            immediate_result=immediate_result,
            location_name=location_name,
        )
        self._decisions[did] = rec
        return did

    def schedule_event(
        self,
        source_decision_id: str,
        trigger_turn: int,
        description: str,
        effect_key: str,
        effect_params: Dict[str, Any],
        causal_text: str,
        condition: Optional[Callable] = None,
        event_id: Optional[str] = None,
    ) -> str:
        """Schedule a future event and link it to a decision. Returns event ID."""
        eid = event_id or f"evt_{uuid.uuid4().hex[:8]}"
        event = ScheduledEvent(
            event_id=eid,
            source_decision_id=source_decision_id,
            trigger_turn=trigger_turn,
            description=description,
            effect_key=effect_key,
            effect_params=effect_params,
            causal_text=causal_text,
            condition=condition,
        )
        self._events[eid] = event

        # link back to decision
        if source_decision_id in self._decisions:
            self._decisions[source_decision_id].scheduled_event_ids.append(eid)

        return eid

    def cancel_event(self, event_id: str) -> bool:
        """Cancel a pending event. Returns True if the event existed."""
        if event_id in self._events and not self._events[event_id].fired:
            self._events[event_id].cancelled = True
            return True
        return False

    def tick(self, current_turn: int, model_state: Any) -> List[ScheduledEvent]:
        """
        Evaluate all pending events for the current turn.

        Returns a list of ScheduledEvent objects that fired this turn so the
        caller can apply their effects.
        """
        fired: List[ScheduledEvent] = []
        for event in self._events.values():
            if event.fired or event.cancelled:
                continue
            if current_turn < event.trigger_turn:
                continue
            # check optional condition
            if event.condition is not None:
                try:
                    if not event.condition(model_state):
                        # condition failed → cancel
                        event.cancelled = True
                        continue
                except Exception:
                    event.cancelled = True
                    continue
            event.fired = True
            self._fired_log.append(event)
            fired.append(event)
        return fired

    # ---------------------------------------------------------------------- #
    # Introspection helpers                                                    #
    # ---------------------------------------------------------------------- #

    def get_decision_chain(self, decision_id: str) -> List[ChainNode]:
        """Build the butterfly-effect chain for a single decision."""
        chain: List[ChainNode] = []
        rec = self._decisions.get(decision_id)
        if rec is None:
            return chain

        chain.append(ChainNode(
            label=rec.action.replace("_", " ").title(),
            detail=rec.description,
            node_type="decision",
        ))

        for eid in rec.scheduled_event_ids:
            evt = self._events.get(eid)
            if evt is None:
                continue
            node_type = "consequence" if evt.fired else "environment"
            chain.append(ChainNode(
                label=evt.effect_key.replace("_", " ").title(),
                detail=evt.description,
                node_type=node_type,
            ))

        return chain

    def get_full_chain(self) -> List[Tuple[DecisionRecord, List[ScheduledEvent]]]:
        """Return all decisions paired with their events."""
        result = []
        for rec in self._decisions.values():
            events = [self._events[eid] for eid in rec.scheduled_event_ids if eid in self._events]
            result.append((rec, events))
        return result

    def get_all_decisions(self) -> List[DecisionRecord]:
        return list(self._decisions.values())

    def get_fired_events(self) -> List[ScheduledEvent]:
        return list(self._fired_log)

    def get_pending_events(self) -> List[ScheduledEvent]:
        return [e for e in self._events.values() if not e.fired and not e.cancelled]

    def reset(self):
        """Clear all state (used on game restart)."""
        self._decisions.clear()
        self._events.clear()
        self._fired_log.clear()

    def decision_summary(self) -> List[Dict[str, Any]]:
        """Compact summary for the UI panel."""
        rows = []
        for rec in sorted(self._decisions.values(), key=lambda r: r.turn):
            events = [self._events[eid] for eid in rec.scheduled_event_ids if eid in self._events]
            rows.append({
                "turn":      rec.turn,
                "action":    rec.action.replace("_", " ").title(),
                "desc":      rec.description,
                "result":    rec.immediate_result,
                "events":    [{"desc": e.description, "fired": e.fired, "turn": e.trigger_turn} for e in events],
            })
        return rows
