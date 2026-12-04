"""Binary and Event-Transition Logic arithmetic primitives, starting with a ripple adder."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product

from .logic_gates import LogicGate
from .state import LogicState, Transition
from .transistor import transition_detection_metrics


@dataclass(frozen=True)
class FullAdderTruthRow:
    a: LogicState
    b: LogicState
    cin: LogicState
    sum: LogicState
    cout: LogicState


class FullAdder:
    def __init__(self, name: str = "FA_2BIT", delay_seconds: float = 7.0, area_m2: float = 34e-12, power_w: float = 1.0e-6) -> None:
        self.name = name
        self.gate = LogicGate(name + "_FA", "XOR", 2, delay_seconds, area_m2, power_w)

    @staticmethod
    def _level(state: LogicState) -> int:
        return 0 if state in (LogicState.OFF, LogicState.RISING) else 1

    def evaluate(self, a: LogicState, b: LogicState, cin: LogicState) -> tuple[LogicState, LogicState, LogicState, LogicState, LogicState]:
        a0, b0, c0 = self._level(a), self._level(b), self._level(cin)
        # sum = a XOR b XOR cin; carry = majority(a,b,cin)
        sum_ab = int(bool(a0) ^ bool(b0))
        sum = int(bool(sum_ab) ^ bool(c0))
        carry = int(bool(a0) and bool(b0)) or int(bool(a0) and bool(c0)) or int(bool(b0) and bool(c0))
        sum_state = LogicState.OFF if sum == 0 else LogicState.ON
        carry_state = LogicState.OFF if carry == 0 else LogicState.ON
        return a, b, cin, sum_state, carry_state

    def truth_table(self) -> tuple[FullAdderTruthRow, ...]:
        rows: list[FullAdderTruthRow] = []
        for a, b, cin in product((LogicState.OFF, LogicState.ON), repeat=3):
            _, _, _, sum_state, carry_state = self.evaluate(a, b, cin)
            rows.append(FullAdderTruthRow(a, b, cin, sum_state, carry_state))
        return tuple(rows)


class RippleAdder:
    def __init__(self, width: int = 4, name: str = "RIPPLE_ADDER") -> None:
        self.width = width
        self.fa = FullAdder(name + "_FA")

    def add(self, a: int, b: int) -> list[int]:
        result = list(a)
        carry = 0
        for i in range(self.width):
            a_bit = (a >> i) & 1
            b_bit = (b >> i) & 1
            _, _, _, sum_bit, carry = self.fa.evaluate(LogicState.OFF if a_bit == 0 else LogicState.ON, LogicState.OFF if b_bit == 0 else LogicState.ON, LogicState.OFF if carry == 0 else LogicState.ON)
            result[i] = sum_bit
            carry = int(carry)
        return result

    def add_states(self, a: int, b: int) -> tuple[list[int], int]:
        result = self.add(a, b)
        carry = 0
        for i in range(self.width):
            a_bit = (a >> i) & 1
            b_bit = (b >> i) & 1
            _, _, _, sum_bit, carry = self.fa.evaluate(LogicState.OFF if a_bit == 0 else LogicState.ON, LogicState.OFF if b_bit == 0 else LogicState.ON, LogicState.OFF if carry == 0 else LogicState.ON)
            result[i] = sum_bit
            carry = int(carry)
        return result, carry

    def truth_table(self) -> tuple[FullAdderTruthRow, ...]:
        return self.fa.truth_table()


def design_adder_gate(core: str = "binary") -> LogicGate:
    """Design-level ADD_4BIT gate for the requested core."""
    if core == "four_state":
        detection_delay_s, detection_overhead_m2 = transition_detection_metrics()
        return LogicGate(
            "ADD_4BIT", "XOR", 4, 25.0e-9, 220e-12, 4.0e-6,
            transition_detection_overhead_m2=detection_overhead_m2,
            effective_info_bits=5.0, logic_depth=5, transistor_count=48, detection_delay_s=detection_delay_s,
        )
    return LogicGate("ADD_4BIT", "XOR", 4, 25.0e-9, 180e-12, 3.0e-6, effective_info_bits=4.0, logic_depth=4, transistor_count=36)
