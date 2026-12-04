"""Four-state transistor-level logic and CPU simulation package."""

from .adder import FullAdder, RippleAdder
from .benchmark import GateBenchmarkResult, compare_core_metrics, run_gate_benchmarks
from .cpu import CPUResult, EventDrivenCpu, SimpleCpu
from .events import EdgeDetector, Event, EventHold, PulseWidthDetector, SequenceDetector
from .flipflop import BinaryDFlipFlop, DFlipFlop, FourStateDFlipFlop
from .logic_gates import AND, OR, XOR, LogicGate, binary_and_gate, binary_not_gate, binary_or_gate, binary_xor_gate
from .state import LogicState, Transition
from .transistor import Transistor, propagation_delay_ns, switching_energy_joules

__all__ = [
    "AND",
    "OR",
    "XOR",
    "BinaryDFlipFlop",
    "DFlipFlop",
    "EdgeDetector",
    "EventDrivenCpu",
    "Event",
    "EventHold",
    "FullAdder",
    "FourStateDFlipFlop",
    "GateBenchmarkResult",
    "LogicGate",
    "PulseWidthDetector",
    "RippleAdder",
    "SequenceDetector",
    "SimpleCpu",
    "Transistor",
    "Transition",
    "binary_and_gate",
    "binary_not_gate",
    "binary_or_gate",
    "binary_xor_gate",
    "compare_core_metrics",
    "propagation_delay_ns",
    "run_gate_benchmarks",
    "switching_energy_joules",
    "LogicState",
]
