"""Flip-flop and transition-state memory elements."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product

from .logic_gates import LogicGate
from .state import LogicState, Transition, destination_level, source_level, transition_state
from .transistor import transition_detection_metrics


@dataclass(frozen=True)
class FFTruthRow:
    q: LogicState
    d: LogicState
    clock: LogicState
    q_next: LogicState
    transition: Transition


class DFlipFlop:
    def __init__(self, name: str, delay_seconds: float, area_m2: float, power_w: float) -> None:
        self.name = name
        self.gate = LogicGate(name + "_D", "NOT", 1, delay_seconds, area_m2, power_w)
        # The actual storage gate is modeled directly; the LogicGate wrapper is kept
        # for uniform delay/area accounting in the gate-level benchmark.

    def evaluate(self, q: LogicState, d: LogicState, clock: LogicState) -> tuple[LogicState, Transition]:
        # Active-high D flip-flop. The stored data is the destination level for
        # stable bits and transition states, while the visible output follows the
        # source-to-destination transition when a change occurs.
        data_level = destination_level(d)
        q_next = LogicState.OFF if data_level == 0 else LogicState.ON
        source = source_level(q)
        destination = destination_level(q_next)
        output = transition_state(source, destination)
        transition = Transition(output, LogicState.OFF if source == 0 else LogicState.ON, LogicState.ON if destination == 1 else LogicState.OFF)
        return q_next, transition

    def truth_table(self) -> tuple[FFTruthRow, ...]:
        rows: list[FFTruthRow] = []
        for q, d, clock in product(
            (LogicState.OFF, LogicState.RISING, LogicState.ON, LogicState.FALLING),
            repeat=3,
        ):
            q_next, transition = self.evaluate(q, d, clock)
            rows.append(FFTruthRow(q, d, clock, q_next, transition))
        return tuple(rows)


class FourStateDFlipFlop(DFlipFlop):
    def __init__(self, name: str = "4STATE_DFF", delay_seconds: float = 5.0, area_m2: float = 36e-12, power_w: float = 0.9e-6) -> None:
        super().__init__(name, delay_seconds, area_m2, power_w)


class BinaryDFlipFlop(DFlipFlop):
    def __init__(self, name: str = "BINARY_DFF", delay_seconds: float = 5.0, area_m2: float = 30e-12, power_w: float = 0.8e-6) -> None:
        super().__init__(name, delay_seconds, area_m2, power_w)
        self.gate = LogicGate(name + "_D", "NOT", 1, delay_seconds, area_m2, power_w)


def design_dff_gate(core: str = "binary") -> LogicGate:
    """Design-level D flip-flop gate for the requested core."""
    if core == "four_state":
        detection_delay_s, detection_overhead_m2 = transition_detection_metrics()
        return LogicGate(
            "DFF_2BIT", "NOT", 1, 5.0e-9, 38e-12, 1.0e-6,
            transition_detection_overhead_m2=detection_overhead_m2,
            effective_info_bits=2.0, logic_depth=2, transistor_count=8, detection_delay_s=detection_delay_s,
        )
    return LogicGate("DFF_2BIT", "NOT", 1, 5.0e-9, 30e-12, 0.8e-6, effective_info_bits=1.0, logic_depth=1, transistor_count=6)
