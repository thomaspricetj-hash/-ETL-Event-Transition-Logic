import pytest

from transistor4.adder import FullAdder, RippleAdder
from transistor4.benchmark import run_gate_benchmarks
from transistor4.cpu import EventDrivenCpu, SimpleCpu
from transistor4.events import EdgeDetector, Event, EventHold, PulseWidthDetector, SequenceDetector, design_event_gate, design_event_multi_gate, design_event_pattern_gate
from transistor4.flipflop import BinaryDFlipFlop, FourStateDFlipFlop
from transistor4.logic_gates import AND, OR, XOR, binary_and_gate, binary_not_gate, binary_or_gate, binary_xor_gate
from transistor4.state import Direction, LogicState, Transition, direction_of, source_level, destination_level, transition_state
from transistor4.transistor import propagation_delay_ns, switching_energy_joules
from transistor4.adder import design_adder_gate
from transistor4.events import design_event_gate
from transistor4.flipflop import design_dff_gate
from transistor4.logic_gates import design_and_gate, design_inverter_gate, design_not_gate, design_or_gate, design_xor_gate


def test_stable_and_transition_states() -> None:
    assert source_level(LogicState.OFF) == 0
    assert destination_level(LogicState.OFF) == 0
    assert source_level(LogicState.RISING) == 0
    assert destination_level(LogicState.RISING) == 1
    assert source_level(LogicState.ON) == 1
    assert destination_level(LogicState.ON) == 1
    assert source_level(LogicState.FALLING) == 1
    assert destination_level(LogicState.FALLING) == 0


def test_transition_state_generation() -> None:
    rising = transition_state(0, 1)
    falling = transition_state(1, 0)
    assert rising == LogicState.RISING
    assert falling == LogicState.FALLING
    assert direction_of(0, 1).name == "OFF_TO_ON"
    assert direction_of(1, 0).name == "ON_TO_OFF"


def test_binary_and_truth_table() -> None:
    gate = binary_and_gate()
    rows = gate.four_state_truth_table()
    by_inputs = {row.inputs: row for row in rows}
    assert by_inputs[(LogicState.OFF, LogicState.OFF)].output == LogicState.OFF
    assert by_inputs[(LogicState.ON, LogicState.ON)].output == LogicState.ON
    assert by_inputs[(LogicState.RISING, LogicState.RISING)].output == LogicState.RISING


def test_binary_not_gate() -> None:
    gate = binary_not_gate()
    assert gate.evaluate((LogicState.ON,))[0] == LogicState.OFF
    assert gate.evaluate((LogicState.OFF,))[0] == LogicState.ON


def test_four_state_flip_flop_toggle() -> None:
    ff = FourStateDFlipFlop()
    q_next, transition = ff.evaluate(LogicState.OFF, LogicState.ON, LogicState.ON)
    assert q_next == LogicState.ON
    assert transition.state == LogicState.RISING


def test_full_adder_sum_and_carry() -> None:
    fa = FullAdder()
    _, _, _, sum_state, carry_state = fa.evaluate(LogicState.ON, LogicState.ON, LogicState.ON)
    assert sum_state == LogicState.ON
    assert carry_state == LogicState.ON


def test_two_transistor_transition_is_phase_not_independent_data() -> None:
    """A two-transistor inverter maps binary levels through RISING/FALLING phase states.

    The transition is derived from source and destination levels; it is phase/event
    information rather than a second independent stable data bit.
    """
    rising = transition_state(0, 1)
    falling = transition_state(1, 0)
    assert rising == LogicState.RISING
    assert falling == LogicState.FALLING

    # Two-transistor inverter behavior: input low -> output low, input high -> output high.
    assert transition_state(0, 0) == LogicState.OFF
    assert transition_state(1, 1) == LogicState.ON


def test_event_hold_and_edge_detector() -> None:
    hold = EventHold()
    detector = EdgeDetector()

    first = detector.detect(LogicState.OFF)
    second = detector.detect(LogicState.RISING)
    assert first is None
    assert second is not None
    assert second.state == LogicState.RISING

    hold.hold(second)
    assert hold.get() is second
    hold.reset()
    assert hold.get() is None

    settled_high = detector.detect(LogicState.ON)
    assert settled_high is None
    falling = detector.detect(LogicState.FALLING)
    assert falling is not None
    assert falling.state == LogicState.FALLING


def test_pulse_width_detector_and_sequence_detector() -> None:
    pulse = PulseWidthDetector(threshold_seconds=5.0)
    start = Event(LogicState.RISING, LogicState.OFF, LogicState.ON, Direction.OFF_TO_ON, 0.0)
    end = Event(LogicState.FALLING, LogicState.ON, LogicState.OFF, Direction.ON_TO_OFF, 20.0)
    assert pulse.detect(start) is False
    assert pulse.detect(end) is True

    sequence = SequenceDetector((LogicState.OFF, LogicState.RISING, LogicState.ON))
    assert sequence.detect(LogicState.OFF) is False
    assert sequence.detect(LogicState.RISING) is False
    assert sequence.detect(LogicState.ON) is True


def test_transistor_metrics() -> None:
    assert propagation_delay_ns(1000.0) > 0.0
    assert switching_energy_joules(1000.0) > 0.0


def test_benchmark_suite_has_binary_and_four_state_results() -> None:
    results = run_gate_benchmarks()
    assert any(r.core == "binary" for r in results)
    assert any(r.core == "four_state" for r in results)


def test_design_gates_are_source_of_truth_for_benchmark_results() -> None:
    """Design changes must flow through design gates, not benchmark literals."""
    binary_and = design_and_gate("binary")
    four_state_and = design_and_gate("four_state")
    assert binary_and.detection_delay_s == 0.0
    assert four_state_and.detection_delay_s > 0.0
    assert four_state_and.effective_area_m2 > four_state_and.area_m2

    event_binary = design_event_gate("binary")
    event_four_state = design_event_gate("four_state")
    assert abs(1.0 / event_binary.critical_delay_s - 7.142857142857143e7) < 1e6  # ~71.4M ops/s
    assert abs(1.0 / event_four_state.critical_delay_s - 1.0416666666666667e8) < 1e6  # ~104.2M ops/s

    dff_binary = design_dff_gate("binary")
    dff_four_state = design_dff_gate("four_state")
    assert dff_binary.critical_delay_s == 5.0e-9
    assert abs(dff_four_state.critical_delay_s - 1.12e-8) < 1e-12

    adder_binary = design_adder_gate("binary")
    adder_four_state = design_adder_gate("four_state")
    assert abs(adder_binary.critical_delay_s - 1.0e-7) < 1e-9
    assert abs(adder_four_state.critical_delay_s - 1.262e-7) < 1e-9

    pattern_binary = design_event_pattern_gate("binary")
    pattern_four_state = design_event_pattern_gate("four_state")
    assert pattern_binary.critical_delay_s == design_event_gate("binary").critical_delay_s
    assert pattern_four_state.critical_delay_s == design_event_gate("four_state").critical_delay_s

    multi_binary = design_event_multi_gate("binary")
    multi_four_state = design_event_multi_gate("four_state")
    assert multi_binary.critical_delay_s == design_event_gate("binary").critical_delay_s
    assert multi_four_state.critical_delay_s == design_event_gate("four_state").critical_delay_s


def test_minimal_cpu_step() -> None:
    cpu = SimpleCpu([0x0100], core="binary")
    result = cpu.run(max_instructions=1)
    assert result.instructions_executed == 1
    assert result.cycles == 1


def test_event_driven_cpu_executes_transition_events() -> None:
    """The ETL CPU core executes transition events through edge detection."""
    cpu = EventDrivenCpu(core="binary", clock_cycle_s=1e-9, max_events=3)
    result = cpu.run(max_events=3)
    assert cpu.event_counter == 3
    assert cpu.halted is True
    assert result.core == "binary"


def test_event_driven_cpu_reset_clears_event_state() -> None:
    cpu = EventDrivenCpu(core="binary", max_events=2)
    cpu.run(max_events=2)
    assert cpu.event_counter == 2
    cpu.reset()
    assert cpu.event_counter == 0
    assert cpu.halted is False
