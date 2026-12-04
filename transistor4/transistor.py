"""CMOS transistor-level delay, capacitance, energy, and noise models."""

from __future__ import annotations

from dataclasses import dataclass


VDD = 1.0  # volts
NMOS_VTH = 0.4  # volts
PMOS_VTH = 0.6  # volts
IDRIVE_NMOS_A_PER_UM2 = 0.45
IDRIVE_PMOS_A_PER_UM2 = 0.90
NOISE_MARGIN_LOW_V = 0.35
NOISE_MARGIN_HIGH_V = 0.35

# Design-level transition detection sensing/decode cost (Event-Transition Logic only).
DETECTION_DELAY_S = 1.2e-9  # seconds
DETECTION_OVERHEAD_M2 = 2.0e-12  # square meters


@dataclass(frozen=True)
class Transistor:
    name: str
    kind: str  # NMOS or PMOS
    width_um: float
    length_um: float = 0.18
    threshold_voltage_v: float = NMOS_VTH

    @property
    def drive_current_a(self) -> float:
        factor = IDRIVE_NMOS_A_PER_UM2 if self.kind == "NMOS" else IDRIVE_PMOS_A_PER_UM2
        area_um2 = max(0.01, self.width_um * self.length_um)
        return factor * area_um2


def inverter_transistor_count(n_input: int) -> int:
    """Rough CMOS inverter count for an AND/OR/NAND-style gate with a final inverter."""
    return max(2, int(2 * n_input * 2))


def propagation_delay_ns(output_capacitance_fF: float, transistor_count: int = 4, input_transition_time_ns: float = 1.0) -> float:
    """RC propagation delay with a small inverter-chain correction."""
    capacitance_fF = max(0.1, output_capacitance_fF)
    capacitance_f = capacitance_fF * 1e-15
    effective_current_a = max(0.05, 0.35 * transistor_count)
    delay_s = max(0.5e-9, 0.69 * capacitance_f / (effective_current_a * VDD))
    return max(0.5, (delay_s * 1e9) + 0.35 * input_transition_time_ns)


def switching_energy_joules(output_capacitance_fF: float, transitions: int = 1) -> float:
    """Energy per resolved switching event: E = 0.5 * C * Vdd^2."""
    capacitance_fF = max(0.1, output_capacitance_fF)
    energy_j = 0.5 * (capacitance_fF * 1e-15) * (VDD ** 2)
    return energy_j * max(0, transitions - 1) + energy_j * transitions if transitions else 0.0


def noise_margin_v() -> tuple[float, float]:
    """Binary inverter low/high noise margins from input and output thresholds."""
    low_v = NOISE_MARGIN_LOW_V - 0.0
    high_v = 1.0 - NOISE_MARGIN_HIGH_V
    return low_v, high_v


def transition_detection_metrics() -> tuple[float, float]:
    """Extra delay and area cost for sensing/measuring a transition direction."""
    return DETECTION_DELAY_S, DETECTION_OVERHEAD_M2  # seconds, square meters


def load_capacitance_metrics(transistor_count: int) -> tuple[float, float]:
    """Typical output capacitance in fF and dynamic power coefficient."""
    return 2.0 + 0.7 * transistor_count, 0.35e-6 * max(1, transistor_count)
