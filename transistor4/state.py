"""Four-state logic encoding and transition helpers."""

from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum


class LogicState(IntEnum):
    """Four-state level/phase encoding used by the experimental core."""

    OFF = 0        # stable low
    RISING = 1     # low -> high transition
    ON = 2         # stable high
    FALLING = 3   # high -> low transition


class Direction(IntEnum):
    OFF_TO_ON = 1
    ON_TO_OFF = 2


@dataclass(frozen=True)
class Transition:
    state: LogicState
    source: LogicState
    destination: LogicState
    direction: Direction | None = None
    duration: float | None = None

    @property
    def is_stable(self) -> bool:
        return self.source == self.destination

    @property
    def level(self) -> int:
        return int(self.source)

    @property
    def destination_level(self) -> int:
        return int(self.destination)


def source_level(state: LogicState) -> int:
    """Source level of a stable or transitional state."""
    if state == LogicState.OFF:
        return 0
    if state == LogicState.RISING:
        return 0
    if state == LogicState.ON:
        return 1
    if state == LogicState.FALLING:
        return 1
    raise ValueError(f"Unknown logic state: {state}")


def destination_level(state: LogicState) -> int:
    """Destination level of a stable or transitional state."""
    if state in (LogicState.OFF, LogicState.RISING):
        return 0 if state == LogicState.OFF else 1
    if state in (LogicState.ON, LogicState.FALLING):
        return 1 if state == LogicState.ON else 0
    raise ValueError(f"Unknown logic state: {state}")


def transition_state(source: int, destination: int, direction: Direction | None = None, duration: float | None = None) -> LogicState:
    """Build a logic state from source and destination levels."""
    source = int(source)
    destination = int(destination)
    if source == destination:
        return LogicState.OFF if source == 0 else LogicState.ON
    if source == 0 and destination == 1:
        return LogicState.RISING
    if source == 1 and destination == 0:
        return LogicState.FALLING
    raise ValueError(f"Invalid transition source/destination pair: {source}->{destination}")


def direction_of(source: int, destination: int) -> Direction:
    if source == 0 and destination == 1:
        return Direction.OFF_TO_ON
    if source == 1 and destination == 0:
        return Direction.ON_TO_OFF
    return Direction.OFF_TO_ON


def is_stable(state: LogicState) -> bool:
    return state.source == state.destination if isinstance(state, Transition) else source_level(state) == destination_level(state)


def is_transition(state: LogicState) -> bool:
    return source_level(state) != destination_level(state)


def binary_state(value: int) -> LogicState:
    """Map a binary bit (0/1) to the stable OFF/ON states."""
    return LogicState.OFF if int(value) == 0 else LogicState.ON


def state_name(state: LogicState) -> str:
    return {
        LogicState.OFF: "OFF",
        LogicState.RISING: "RISING",
        LogicState.ON: "ON",
        LogicState.FALLING: "FALLING",
    }[state]
