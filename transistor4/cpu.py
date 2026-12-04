"""Minimal conventional and Event-Transition Logic CPU cores used by the benchmark."""

from __future__ import annotations

from dataclasses import dataclass

from .events import EdgeDetector, design_event_gate
from .state import LogicState


@dataclass(frozen=True)
class CPUResult:
    core: str
    cycles: int
    instructions_executed: int


class SimpleCpu:
    def __init__(self, program: list[int], core: str = "binary", clock_cycle_s: float = 1e-9) -> None:
        self.program = program
        self.pc = 0
        self.registers = [0, 0, 0, 0]
        self.accumulator = 0
        self.core = core
        self.clock_cycle_s = clock_cycle_s
        self.halted = False

    def reset(self) -> None:
        self.pc = 0
        self.registers = [0, 0, 0, 0]
        self.accumulator = 0
        self.halted = False

    def step(self) -> tuple[float, int, bool]:
        if self.halted:
            return self.clock_cycle_s, self.clock_cycle_s, True
        if self.pc < 0 or self.pc >= len(self.program):
            return self.clock_cycle_s, self.clock_cycle_s, True

        instruction = self.program[self.pc]
        opcode = (instruction >> 8) & 0xFF
        operand = instruction & 0xFF

        cycles = 1
        halted = False
        next_pc = self.pc + 1

        if opcode == 0x00:  # NOP
            pass
        elif opcode == 0x01:  # HALT
            halted = True
        elif opcode == 0x10:  # MOV Rd, A
            self.registers[operand] = self.accumulator
        elif opcode == 0x11:  # ADD Rd, A
            self.registers[operand] = (self.registers[operand] + self.accumulator) & 0xFF
        elif opcode == 0x20:  # JMP addr
            next_pc = operand
            cycles = 2
        else:
            halted = True

        self.pc = next_pc
        return self.clock_cycle_s, cycles, halted

    def run(self, max_instructions: int = 1024) -> CPUResult:
        executed = 0
        total_cycles = 0
        for _ in range(max_instructions):
            cycle_s, cycles, halted = self.step()
            total_cycles += cycles
            executed += 1
            if halted:
                break
        return CPUResult(core=self.core, cycles=total_cycles, instructions_executed=executed)


class EventDrivenCpu:
    """Event-Transition Logic CPU that executes transition events via edge detection."""

    def __init__(self, core: str = "binary", clock_cycle_s: float | None = None, max_events: int = 1024) -> None:
        self.core = core
        self.detector = EdgeDetector()
        self.event_counter = 0
        self.max_events = max_events
        self.halted = False
        if clock_cycle_s is None:
            design = design_event_gate(core)
            self.clock_cycle_s = design.critical_delay_s / design.logic_depth if design.logic_depth > 0 else design.critical_delay_s
        else:
            self.clock_cycle_s = clock_cycle_s

    def reset(self) -> None:
        self.detector = EdgeDetector()
        self.event_counter = 0
        self.halted = False

    def step(self, current: LogicState, duration: float | None = None) -> tuple[float, int, bool]:
        event = self.detector.detect(current, duration)
        halted = self.halted
        cycles = 1
        if event is not None and event.state == LogicState.RISING:
            self.event_counter += 1
            if self.event_counter >= self.max_events:
                self.halted = True
        return self.clock_cycle_s, cycles, halted

    def run(self, max_events: int | None = None) -> CPUResult:
        limit = self.max_events if max_events is None else max_events
        executed = 0
        total_cycles = 0
        state = LogicState.OFF
        while not self.halted and executed < limit * 2:
            cycle_s, cycles, halted = self.step(state, duration=self.clock_cycle_s * 0.5 if state == LogicState.ON else None)
            total_cycles += cycles
            executed += 1
            state = LogicState.ON if state == LogicState.OFF else LogicState.OFF
        return CPUResult(core=self.core, cycles=total_cycles, instructions_executed=executed)
