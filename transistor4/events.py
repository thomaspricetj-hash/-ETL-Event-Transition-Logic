"""Event-driven logic primitives for Event-Transition Logic transitions."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from .logic_gates import LogicGate
from .state import Direction, LogicState, source_level, destination_level, transition_state
from .transistor import transition_detection_metrics


@dataclass(frozen=True)
class Event:
    state: LogicState
    source: LogicState
    destination: LogicState
    direction: Direction | None = None
    duration: float | None = None


@dataclass(frozen=True)
class EdgeDetection:
    event: Event | None
    previous: LogicState
    current: LogicState
    duration: float | None


class EventHold:
    """Hold a detected transition event for downstream first-class use."""

    def __init__(self) -> None:
        self._event: Event | None = None

    def hold(self, event: Event | None) -> None:
        self._event = event

    def get(self) -> Event | None:
        event = self._event
        self._event = None
        return event

    def reset(self) -> None:
        self._event = None


class EdgeDetector:
    """Detect rising/falling transitions from stable or transitional logic states."""

    def __init__(self) -> None:
        self._previous: LogicState = LogicState.OFF
        self._last_event: Event | None = None

    def detect(self, current: LogicState, duration: float | None = None) -> Event | None:
        source = source_level(self._previous)
        destination = destination_level(current)
        event: Event | None = None
        if source != destination:
            state = transition_state(source, destination)
            direction = Direction.OFF_TO_ON if source == 0 and destination == 1 else Direction.ON_TO_OFF
            event = Event(
                state,
                LogicState.OFF if source == 0 else LogicState.ON,
                LogicState.ON if destination == 1 else LogicState.OFF,
                direction,
                duration,
            )
            self._last_event = event
            # A transition state already encodes arrival at its destination;
            # advance the detector to that stable level to avoid re-detecting it.
            self._previous = LogicState.ON if state == LogicState.RISING else LogicState.OFF
        else:
            self._previous = current
        return event


class PulseWidthDetector:
    """Detect whether a rising-to-falling transition lasts at least a threshold."""

    def __init__(self, threshold_seconds: float) -> None:
        self.threshold_seconds = threshold_seconds
        self._start_event: Event | None = None

    def detect(self, event: Event) -> bool:
        if event.state == LogicState.RISING:
            self._start_event = event
            return False
        if event.state == LogicState.FALLING and self._start_event is not None:
            start_duration = self._start_event.duration or 0.0
            end_duration = event.duration or 0.0
            width = (end_duration - start_duration) if event.duration is not None and self._start_event.duration is not None else 0.0
            passed = width >= self.threshold_seconds
            self._start_event = None
            return passed
        return False


class SequenceDetector:
    """Detect a sequence of logic states/events."""

    def __init__(self, pattern: Sequence[LogicState]) -> None:
        self.pattern = tuple(pattern)
        self._history: list[LogicState] = []

    def detect(self, current: LogicState) -> bool:
        self._history.append(current)
        if len(self._history) > len(self.pattern):
            self._history.pop(0)
        return tuple(self._history[-len(self.pattern) :]) == self.pattern


def design_event_gate(core: str = "binary") -> LogicGate:
    """Design-level Event rise-count gate for the requested core."""
    if core == "four_state":
        detection_delay_s, detection_overhead_m2 = transition_detection_metrics()
        return LogicGate(
            "EVENT_RISE_COUNT", "EVENT_RISE_COUNT", 2, 4.2e-9, 22e-12, 0.45e-6,
            transition_detection_overhead_m2=detection_overhead_m2,
            effective_info_bits=2.0, logic_depth=2, transistor_count=6, detection_delay_s=detection_delay_s,
        )
    return LogicGate("EVENT_RISE_COUNT", "EVENT_RISE_COUNT", 2, 7.0e-9, 30e-12, 0.8e-6, effective_info_bits=1.0, logic_depth=2, transistor_count=6)


def design_event_pattern_gate(core: str = "binary") -> LogicGate:
    """Design-level event pattern gate for transition-state pattern counting."""
    design = design_event_gate(core)
    return LogicGate(
        design.name,
        design.op,
        design.input_count,
        design.delay_seconds,
        design.area_m2,
        design.power_w,
        transition_detection_overhead_m2=design.transition_detection_overhead_m2,
        effective_info_bits=design.effective_info_bits,
        logic_depth=design.logic_depth,
        transistor_count=design.transistor_count,
        detection_delay_s=design.detection_delay_s,
    )


def design_event_multi_gate(core: str = "binary") -> LogicGate:
    """Design-level multi-event correlation gate for deeper transition-state counting."""
    design = design_event_gate(core)
    return LogicGate(
        design.name,
        design.op,
        design.input_count,
        design.delay_seconds,
        design.area_m2,
        design.power_w,
        transition_detection_overhead_m2=design.transition_detection_overhead_m2,
        effective_info_bits=design.effective_info_bits,
        logic_depth=design.logic_depth,
        transistor_count=design.transistor_count,
        detection_delay_s=design.detection_delay_s,
    )


def design_hybrid_event_gate(core: str = "binary", use_events: bool = True) -> LogicGate:
    """Design-level hybrid event design: binary fast path or event encoding."""
    design = design_event_gate(core)
    if not use_events:
        design.detection_delay_s = 0.0
        design.transition_detection_overhead_m2 = 0.0
    return design
