# Event-Transition Logic State Diagrams

## Binary state machine

```mermaid
stateDiagram-v2
    [*] --> OFF
    OFF --> ON : rising
    ON --> OFF : falling
```

## Event-Transition Logic level/transition encoding

```mermaid
stateDiagram-v2
    [*] --> OFF
    OFF --> RISING : low -> high
    RISING --> ON : transition completes
    ON --> FALLING : high -> low
    FALLING --> OFF : transition completes
```

## Logic behavior examples

### AND gate

- Stable AND:
  - `OFF AND OFF -> OFF`
  - `ON AND ON -> ON`
  - Any `OFF` input forces `OFF`
- Transition AND:
  - `RISING AND RISING -> RISING`
  - `FALLING AND FALLING -> FALLING`
  - Mixed transition inputs resolve to `OFF` when no coherent transition is present.

### OR gate

- Stable OR:
  - `OFF OR OFF -> OFF`
  - `ON OR OFF -> ON`
- Transition OR:
  - Transition-aware source/destination evaluation determines whether the gate outputs a stable level or transition state.

### NOT gate

- `NOT(OFF) -> ON`
- `NOT(ON) -> OFF`
- Transition inversion:
  - `NOT(RISING) -> FALLING`
  - `NOT(FALLING) -> RISING`

### XOR gate

- Stable XOR is the standard binary exclusive-OR.
- Transition-aware source/destination evaluation extends the gate to emit transition states when transition information is meaningful.

## Flip-flop state behavior

The Event-Transition Logic flip-flop observes the data state and clock transition, then produces a next-state transition:

- Stable data `OFF` to `ON` produces `RISING`, followed by stable `ON`.
- Stable data `ON` to `OFF` produces `FALLING`, followed by stable `OFF`.

This allows the architecture to treat transition events as first-class computational results while retaining stable `OFF` and `ON` as the persistent memory states.
