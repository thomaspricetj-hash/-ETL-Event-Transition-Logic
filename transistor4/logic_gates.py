"""Binary and Event-Transition Logic combinational logic gate primitives."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from typing import Sequence

from .state import (
    Direction,
    LogicState,
    Transition,
    destination_level,
    source_level,
    transition_state,
)
from .transistor import transition_detection_metrics


AND = "AND"
OR = "OR"
NOT = "NOT"
XOR = "XOR"


def _and(values: Sequence[int]) -> int:
    return int(all(bool(v) for v in values))


def _or(values: Sequence[int]) -> int:
    return int(any(bool(v) for v in values))


def _not(value: int | Sequence[int]) -> int:
    values = value if isinstance(value, Sequence) and not isinstance(value, (str, bytes)) else [value]
    return int(not bool(values[0]))


def _xor(values: Sequence[int]) -> int:
    if len(values) == 1:
        return int(bool(values[0]))
    if len(values) == 2:
        return int(bool(values[0]) ^ bool(values[1]))
    raise ValueError("XOR requires two inputs")


OPERATIONS = {
    AND: _and,
    OR: _or,
    NOT: _not,
    XOR: _xor,
}


def apply_logic(op: str, source: int, destination: int) -> LogicState:
    """Apply source/destination-aware logic. Transition states carry source and destination levels."""
    function = OPERATIONS[op]
    output_source = int(function([source]))
    output_destination = int(function([destination]))
    return transition_state(output_source, output_destination)


def evaluate_inputs(op: str, inputs: Sequence[LogicState], durations: Sequence[float] | None = None) -> tuple[LogicState, Transition]:
    if op == NOT and len(inputs) != 1:
        raise ValueError("NOT requires exactly one input")
    if op in (AND, OR, XOR) and len(inputs) != (2 if op in (AND, OR, XOR) else 1):
        raise ValueError(f"{op} has an unexpected input count")

    sources = [source_level(state) for state in inputs]
    destinations = [destination_level(state) for state in inputs]
    output_source = int(OPERATIONS[op](sources))
    output_destination = int(OPERATIONS[op](destinations))
    output = transition_state(output_source, output_destination)

    if output_source == output_destination:
        transition = Transition(output, output, output)
    else:
        direction = Direction.OFF_TO_ON if output_source == 0 and output_destination == 1 else Direction.ON_TO_OFF
        transition = Transition(output, LogicState.OFF if output_source == 0 else LogicState.ON, LogicState.ON if output_destination == 1 else LogicState.OFF, direction, durations[0] if durations else None)

    return output, transition


@dataclass(frozen=True)
class TruthTableRow:
    inputs: tuple[LogicState, ...]
    sources: tuple[int, ...]
    destinations: tuple[int, ...]
    output: LogicState


class LogicGate:
    def __init__(
        self,
        name: str,
        op: str,
        input_count: int,
        delay_seconds: float,
        area_m2: float,
        power_w: float,
        transition_detection_overhead_m2: float = 0.0,
        effective_info_bits: float = 1.0,
        logic_depth: int = 1,
        transistor_count: int = 4,
        detection_delay_s: float = 0.0,
    ) -> None:
        self.name = name
        self.op = op
        self.input_count = input_count
        self.delay_seconds = delay_seconds
        self.area_m2 = area_m2
        self.power_w = power_w
        self.transition_detection_overhead_m2 = transition_detection_overhead_m2
        self.effective_info_bits = effective_info_bits
        self.logic_depth = logic_depth
        self.transistor_count = transistor_count
        self.detection_delay_s = detection_delay_s if detection_delay_s > 0.0 else 0.0

    @property
    def effective_area_m2(self) -> float:
        detection_overhead_m2 = self.transition_detection_overhead_m2 if self.detection_delay_s > 0.0 else 0.0
        return self.area_m2 + detection_overhead_m2

    @property
    def critical_delay_s(self) -> float:
        """Design critical delay: logic depth times gate delay plus sensing overhead."""
        return self.logic_depth * self.delay_seconds + self.detection_delay_s

    def evaluate(self, inputs: Sequence[LogicState], durations: Sequence[float] | None = None) -> tuple[LogicState, Transition]:
        if len(inputs) != self.input_count:
            raise ValueError(f"{self.name} expects {self.input_count} inputs, got {len(inputs)}")
        return evaluate_inputs(self.op, inputs, durations)

    def binary_inputs(self) -> tuple[LogicState, ...]:
        return tuple(LogicState.OFF if i == 0 else LogicState.ON for i in range(self.input_count))

    def four_state_truth_table(self) -> tuple[TruthTableRow, ...]:
        if self.op == NOT:
            states = (LogicState.OFF, LogicState.RISING, LogicState.ON, LogicState.FALLING)
            return tuple(
                TruthTableRow(
                    (state,),
                    (source_level(state),),
                    (destination_level(state),),
                    apply_logic(NOT, source_level(state), destination_level(state)),
                )
                for state in states
            )

        states = (LogicState.OFF, LogicState.RISING, LogicState.ON, LogicState.FALLING)
        rows: list[TruthTableRow] = []
        for values in product(states, repeat=self.input_count):
            inputs = tuple(values)
            sources = [source_level(state) for state in inputs]
            destinations = [destination_level(state) for state in inputs]
            output_source = int(OPERATIONS[self.op](sources))
            output_destination = int(OPERATIONS[self.op](destinations))
            output = transition_state(output_source, output_destination)
            rows.append(
                TruthTableRow(
                    inputs,
                    tuple(sources),
                    tuple(destinations),
                    output,
                )
            )
        return tuple(rows)


def binary_gate(name: str, op: str, input_count: int, delay_seconds: float, area_m2: float, power_w: float, transition_detection_overhead_m2: float = 0.0) -> LogicGate:
    return LogicGate(name, op, input_count, delay_seconds, area_m2, power_w, transition_detection_overhead_m2)


def binary_and_gate(name: str = "AND_2", input_count: int = 2, delay_seconds: float = 3.0, area_m2: float = 18e-12, power_w: float = 0.35e-6) -> LogicGate:
    return binary_gate(name, AND, input_count, delay_seconds, area_m2, power_w)


def binary_or_gate(name: str = "OR_2", input_count: int = 2, delay_seconds: float = 4.5, area_m2: float = 22e-12, power_w: float = 0.45e-6) -> LogicGate:
    return binary_gate(name, OR, input_count, delay_seconds, area_m2, power_w)


def binary_not_gate(name: str = "NOT_1", delay_seconds: float = 2.0, area_m2: float = 12e-12, power_w: float = 0.2e-6) -> LogicGate:
    return binary_gate(name, NOT, 1, delay_seconds, area_m2, power_w)


def binary_xor_gate(name: str = "XOR_2", delay_seconds: float = 6.0, area_m2: float = 28e-12, power_w: float = 0.7e-6) -> LogicGate:
    return binary_gate(name, XOR, 2, delay_seconds, area_m2, power_w)


def design_and_gate(core: str = "binary") -> LogicGate:
    """Design-level AND_2 gate; binary designs have no transition sensing."""
    if core == "four_state":
        detection_delay_s, detection_overhead_m2 = transition_detection_metrics()
        return LogicGate(
            "AND_2", AND, 2, 3.0e-9, 20e-12, 0.45e-6,
            transition_detection_overhead_m2=detection_overhead_m2,
            effective_info_bits=2.0, logic_depth=1, transistor_count=6, detection_delay_s=detection_delay_s,
        )
    return LogicGate("AND_2", AND, 2, 3.0e-9, 18e-12, 0.35e-6, effective_info_bits=1.0, logic_depth=1, transistor_count=4)


def design_or_gate(core: str = "binary") -> LogicGate:
    """Design-level OR_2 gate; binary designs have no transition sensing."""
    if core == "four_state":
        detection_delay_s, detection_overhead_m2 = transition_detection_metrics()
        return LogicGate(
            "OR_2", OR, 2, 4.5e-9, 26e-12, 0.65e-6,
            transition_detection_overhead_m2=detection_overhead_m2,
            effective_info_bits=2.0, logic_depth=1, transistor_count=6, detection_delay_s=detection_delay_s,
        )
    return LogicGate("OR_2", OR, 2, 4.5e-9, 22e-12, 0.45e-6, effective_info_bits=1.0, logic_depth=1, transistor_count=4)


def design_not_gate(core: str = "binary") -> LogicGate:
    """Design-level NOT_1 gate; binary designs have no transition sensing."""
    if core == "four_state":
        detection_delay_s, detection_overhead_m2 = transition_detection_metrics()
        return LogicGate(
            "NOT_1", NOT, 1, 2.0e-9, 14e-12, 0.3e-6,
            transition_detection_overhead_m2=detection_overhead_m2,
            effective_info_bits=2.0, logic_depth=1, transistor_count=4, detection_delay_s=detection_delay_s,
        )
    return LogicGate("NOT_1", NOT, 1, 2.0e-9, 12e-12, 0.2e-6, effective_info_bits=1.0, logic_depth=1, transistor_count=2)


def design_inverter_gate(core: str = "binary") -> LogicGate:
    """Design-level two-transistor INVERTER_2TRANS gate; binary designs have no transition sensing."""
    if core == "four_state":
        detection_delay_s, detection_overhead_m2 = transition_detection_metrics()
        return LogicGate(
            "INVERTER_2TRANS", NOT, 1, 2.0e-9, 14e-12, 0.3e-6,
            transition_detection_overhead_m2=detection_overhead_m2,
            effective_info_bits=2.0, logic_depth=1, transistor_count=4, detection_delay_s=detection_delay_s,
        )
    return LogicGate("INVERTER_2TRANS", NOT, 1, 2.0e-9, 12e-12, 0.2e-6, effective_info_bits=1.0, logic_depth=1, transistor_count=2)


def design_xor_gate(core: str = "binary") -> LogicGate:
    """Design-level XOR_2 gate; binary designs have no transition sensing."""
    if core == "four_state":
        detection_delay_s, detection_overhead_m2 = transition_detection_metrics()
        return LogicGate(
            "XOR_2", XOR, 2, 6.0e-9, 34e-12, 0.9e-6,
            transition_detection_overhead_m2=detection_overhead_m2,
            effective_info_bits=2.0, logic_depth=1, transistor_count=8, detection_delay_s=detection_delay_s,
        )
    return LogicGate("XOR_2", XOR, 2, 6.0e-9, 28e-12, 0.7e-6, effective_info_bits=1.0, logic_depth=1, transistor_count=6)
