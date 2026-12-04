# Event-Transition Logic (ETL) — Transistor-Level Logic Simulator

This repository implements a Python simulator for a binary CMOS logic core and an experimental **Event-Transition Logic (ETL)** logic core.

The baseline binary core uses two stable logic states:

- `OFF = 0`
- `ON = 1`

The experimental core extends the encoding to four first-class states:

- `OFF = stable low`
- `RISING = low -> high transition`
- `ON = stable high`
- `FALLING = high -> low transition`

`RISING` and `FALLING` are treated as computational states rather than transient noise. Logic gates consume and produce these states, and flip-flops observe transition direction and duration.

## Quick start

```bash
python -m compileall -q transistor4
python -m transistor4 --benchmark
python -m transistor4 --json
python -m transistor4 --graphs
python -m transistor4 --diagrams
```

Requirements:

- Python 3.11+
- Matplotlib for generated comparison graphs

## Implemented progression

1. Transistor-level delay, capacitance, switching-energy, and noise-margin model.
2. Binary logic gates: AND, OR, NOT, XOR.
3. Event-Transition Logic gates with transition-state handling.
4. Event-Transition Logic flip-flop.
5. Binary adder / Event-Transition Logic arithmetic evaluation.
6. Minimal CPU core and benchmark integration.

The project intentionally starts at the gate level. A full out-of-order CPU is not required to answer the central question: whether transition states create useful information faster than they cost sensing and decoding overhead.

## Deliverables

- `transistor4/` — Python simulator implementation
- `docs/` — state diagrams, timing diagrams, and written analysis
- `outputs/` — generated state/timing diagrams, performance comparison graphs, and benchmark JSON
- `README.md` — this summary

## Current result

The design source of truth is the design layer in `transistor4/` (logic-gate design gates, event design gates, transition-detection design). The gate-level benchmark derives its results from those design gates rather than hand-maintained benchmark literals.

For event-driven workloads, the **Event-Transition Logic (ETL)** design sustains approximately **104.2M events/s**, versus approximately **71.4M events/s** for the binary design — about **1.46× faster** on rise counting. Deeper event designs (`EVENT_PATTERN`, `EVENT_MULTI`) and the design-level hybrid event design (`design_hybrid_event_gate`) extend the event-driven work.

The initial gate-level benchmark shows that the **ETL** core generally has:

- higher critical delay,
- lower maximum frequency,
- higher power,
- higher area overhead,
- and more complex flip-flop/adder paths,

but also exposes additional transition-state information. The written analysis in `docs/analysis.md` evaluates whether that extra information exceeds the sensing and processing cost.
