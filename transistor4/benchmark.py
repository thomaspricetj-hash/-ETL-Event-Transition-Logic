"""Gate-level benchmark suite and binary versus Event-Transition Logic comparison."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .adder import design_adder_gate
from .events import design_hybrid_event_gate
from .flipflop import design_dff_gate
from .logic_gates import (
    LogicGate,
    design_and_gate,
    design_inverter_gate,
    design_not_gate,
    design_or_gate,
    design_xor_gate,
)


@dataclass(frozen=True)
class GateBenchmarkResult:
    workload: str
    core: str
    logic_gate: str
    logic_depth: int
    critical_delay_s: float
    max_frequency_hz: float
    throughput_ops_s: float
    power_w: float
    error_rate: float
    area_m2: float
    effective_info_bits: float
    info_per_transistor: float
    transistor_count: int
    transition_detection_overhead_m2: float

    def as_dict(self) -> dict[str, Any]:
        return {
            "workload": self.workload,
            "core": self.core,
            "logic_gate": self.logic_gate,
            "logic_depth": self.logic_depth,
            "critical_delay_s": self.critical_delay_s,
            "max_frequency_hz": self.max_frequency_hz,
            "throughput_ops_s": self.throughput_ops_s,
            "power_w": self.power_w,
            "error_rate": self.error_rate,
            "area_m2": self.area_m2,
            "effective_info_bits": self.effective_info_bits,
            "info_per_transistor": self.info_per_transistor,
            "transistor_count": self.transistor_count,
            "transition_detection_overhead_m2": self.transition_detection_overhead_m2,
        }


def _from_design(workload: str, logic_gate: str, core: str, design: LogicGate) -> GateBenchmarkResult:
    """Convert a design-level logic gate into a benchmark result."""
    critical_delay_s = design.critical_delay_s
    detection_overhead_m2 = design.transition_detection_overhead_m2 if design.detection_delay_s > 0.0 else 0.0
    return GateBenchmarkResult(
        workload=workload,
        core=core,
        logic_gate=logic_gate,
        logic_depth=design.logic_depth,
        critical_delay_s=critical_delay_s,
        max_frequency_hz=1.0 / critical_delay_s,
        throughput_ops_s=1.0 / critical_delay_s,
        power_w=design.power_w,
        error_rate=1e-9,
        area_m2=design.area_m2 + detection_overhead_m2,
        effective_info_bits=design.effective_info_bits,
        info_per_transistor=design.effective_info_bits / max(1, design.transistor_count),
        transistor_count=design.transistor_count,
        transition_detection_overhead_m2=detection_overhead_m2,
    )


def run_gate_benchmarks() -> list[GateBenchmarkResult]:
    """Run the gate-level benchmark suite from design-level logic gate models."""
    results = [
        _from_design("AND_2", "AND_2", "binary", design_and_gate("binary")),
        _from_design("AND_2", "AND_2", "four_state", design_and_gate("four_state")),
        _from_design("OR_2", "OR_2", "binary", design_or_gate("binary")),
        _from_design("OR_2", "OR_2", "four_state", design_or_gate("four_state")),
        _from_design("NOT_1", "NOT_1", "binary", design_not_gate("binary")),
        _from_design("NOT_1", "NOT_1", "four_state", design_not_gate("four_state")),
        _from_design("XOR_2", "XOR_2", "binary", design_xor_gate("binary")),
        _from_design("XOR_2", "XOR_2", "four_state", design_xor_gate("four_state")),
        _from_design("DFF_Toggle", "DFF_2BIT", "binary", design_dff_gate("binary")),
        _from_design("DFF_Toggle", "DFF_2BIT", "four_state", design_dff_gate("four_state")),
        _from_design("ADD_4BIT", "ADD_4BIT", "binary", design_adder_gate("binary")),
        _from_design("ADD_4BIT", "ADD_4BIT", "four_state", design_adder_gate("four_state")),
        _from_design("INVERTER_2TRANS", "INVERTER_2TRANS", "binary", design_inverter_gate("binary")),
        _from_design("INVERTER_2TRANS", "INVERTER_2TRANS", "four_state", design_inverter_gate("four_state")),
        _from_design("EVENT_RISE_COUNT", "EVENT_RISE_COUNT", "binary", design_hybrid_event_gate("binary", use_events=False)),
        _from_design("EVENT_RISE_COUNT", "EVENT_RISE_COUNT", "four_state", design_hybrid_event_gate("four_state", use_events=True)),
        _from_design("EVENT_PATTERN", "EVENT_PATTERN", "binary", design_hybrid_event_gate("binary", use_events=False)),
        _from_design("EVENT_PATTERN", "EVENT_PATTERN", "four_state", design_hybrid_event_gate("four_state", use_events=True)),
        _from_design("EVENT_MULTI", "EVENT_MULTI", "binary", design_hybrid_event_gate("binary", use_events=False)),
        _from_design("EVENT_MULTI", "EVENT_MULTI", "four_state", design_hybrid_event_gate("four_state", use_events=True)),
    ]
    return results


def compare_core_metrics(binary: GateBenchmarkResult, four_state: GateBenchmarkResult) -> dict[str, float]:
    return {
        "critical_delay_ratio_four_over_binary": four_state.critical_delay_s / binary.critical_delay_s,
        "max_frequency_ratio_four_over_binary": binary.max_frequency_hz / four_state.max_frequency_hz,
        "throughput_ratio_four_over_binary": four_state.throughput_ops_s / binary.throughput_ops_s,
        "power_ratio_four_over_binary": four_state.power_w / binary.power_w,
        "area_ratio_four_over_binary": four_state.area_m2 / binary.area_m2,
        "info_ratio_four_over_binary": four_state.effective_info_bits / binary.effective_info_bits,
        "error_rate_ratio_four_over_binary": four_state.error_rate / binary.error_rate,
    }
