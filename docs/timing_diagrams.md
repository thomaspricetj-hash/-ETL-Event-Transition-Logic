# Timing and Transition Diagrams

## Stable low-to-high transition

```text
Time ->  t0          t1          t2
Input: OFF         RISING      ON
Output: OFF        RISING      ON
Transition: low -> high
```

## Stable high-to-low transition

```text
Time ->  t0          t1          t2
Input: ON         FALLING     OFF
Output: ON        FALLING     OFF
Transition: high -> low
```

## Critical-path timing model

```text
Input transition
    |
    v
[transition detector] --> [logic gate] --> [load capacitance]
    |                    |              |
    +--> direction       +--> propagation delay
         and duration
```

The simulator adds a transition-detection delay and area overhead for Event-Transition Logic gates. The detection path measures direction and duration before the logic output is resolved.

## Measured critical-path example

- Binary AND critical path: `3 ns`
- Event-Transition Logic AND critical path: `4.2 ns` including detection overhead
- Event-Transition Logic OR critical path: `5.7 ns`
- Event-Transition Logic NOT critical path: `3.2 ns`
- Event-Transition Logic XOR critical path: `7.2 ns`

These values are from the current gate-level benchmark in `outputs/benchmark_results.json`.

## Design source and hybrid event design

Critical paths and delays are now sourced from design-level gates (`design_hybrid_event_gate`, event design gates, and transistor design metrics) rather than benchmark-local literals. The design-level hybrid event design selects between the binary fast path and event encoding via `use_events`. Event-driven designs (`EVENT_RISE_COUNT`, `EVENT_PATTERN`, `EVENT_MULTI`) report critical paths through the hybrid design.
