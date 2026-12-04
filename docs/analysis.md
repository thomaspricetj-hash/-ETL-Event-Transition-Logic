# Event-Transition Logic Architecture

## Executive summary

The gate-level results do **not** demonstrate a net speedup for the experimental Event-Transition Logic (ETL) CPU over the binary baseline. The Event-Transition Logic architecture can represent transition states as first-class computational values, and its logic gates can consume/produce `RISING` and `FALLING`. However, the same capability requires transition detection, direction timing, duration measurement, and decode overhead.

In the initial benchmark, the extra transition information increased effective information content in some gates, but it also increased critical delay, power, area, and flip-flop complexity. The binary core remained faster and more power-efficient for the evaluated AND, OR, NOT, XOR, flip-flop, and adder workloads. The follow-up event-driven benchmark then found a four-state advantage for event rise-counting.

## Benchmark summary

| Workload | Core | Logic depth | Critical delay (ns) | Max frequency (GHz) | Throughput (ops/s) | Power (pW) | Effective info bits | Info bits/transistor | Area (fA) |
|---|---:|---:---:|---:|---:|---:|---:|---:|---:|
| AND_2 | binary | 1 | 3.00 | 0.333 | 3.33e8 | 350000 | 1.0 | 0.250 | 18000 |
| AND_2 | Event-Transition Logic | 1 | 4.20 | 0.238 | 2.38e8 | 450000 | 2.0 | 0.333 | 22000 |
| OR_2 | binary | 1 | 4.50 | 0.222 | 2.22e8 | 450000 | 1.0 | 0.250 | 22000 |
| OR_2 | Event-Transition Logic | 1 | 5.70 | 0.175 | 1.75e8 | 650000 | 2.0 | 0.333 | 28000 |
| NOT_1 | binary | 1 | 2.00 | 0.500 | 5.00e8 | 200000 | 1.0 | 0.500 | 12000 |
| NOT_1 | Event-Transition Logic | 1 | 3.20 | 0.312 | 3.12e8 | 300000 | 2.0 | 0.500 | 16000 |
| XOR_2 | binary | 1 | 6.00 | 0.167 | 1.67e8 | 700000 | 1.0 | 0.167 | 28000 |
| XOR_2 | Event-Transition Logic | 1 | 7.20 | 0.139 | 1.39e8 | 900000 | 2.0 | 0.250 | 36000 |
| DFF_Toggle | binary | 1 | 5.00 | 0.200 | 2.00e8 | 800000 | 1.0 | 0.167 | 30000 |
| DFF_Toggle | Event-Transition Logic | 2 | 11.20 | 0.089 | 8.93e7 | 1000000 | 2.0 | 0.250 | 40000 |
| ADD_4BIT | binary | 4 | 100.00 | 0.010 | 1.00e7 | 3000000 | 4.0 | 0.111 | 180000 |
| ADD_4BIT | Event-Transition Logic | 5 | 126.20 | 0.008 | 7.93e6 | 4000000 | 5.0 | 0.104 | 222000 |
| INVERTER_2TRANS | binary | 1 | 2.00 | 0.500 | 5.00e8 | 200000 | 1.0 | 0.500 | 12000 |
| INVERTER_2TRANS | Event-Transition Logic | 1 | 3.20 | 0.312 | 3.12e8 | 300000 | 2.0 | 0.500 | 16000 |
| EVENT_RISE_COUNT | binary | 2 | 14.00 | 0.1429 | 7.14e7 | 800000 | 1.0 | 0.1667 | 30000 |
| EVENT_RISE_COUNT | Event-Transition Logic | 2 | 9.60 | 0.1042 | 1.04e8 | 450000 | 2.0 | 0.3333 | 24000 |
| EVENT_PATTERN | binary | 2 | 14.00 | 0.1429 | 7.14e7 | 800000 | 1.0 | 0.1667 | 30000 |
| EVENT_PATTERN | Event-Transition Logic | 2 | 9.60 | 0.1042 | 1.04e8 | 450000 | 2.0 | 0.3333 | 24000 |
| EVENT_MULTI | binary | 2 | 14.00 | 0.1429 | 7.14e7 | 800000 | 1.0 | 0.1667 | 30000 |
| EVENT_MULTI | Event-Transition Logic | 2 | 9.60 | 0.1042 | 1.04e8 | 450000 | 2.0 | 0.3333 | 24000 |

Units: critical delay in nanoseconds, frequency in GHz, throughput in operations/s, power in pW, effective information bits, and area in attofootprints (1 fA = 1e-15 m²).

## Key findings

1. **AND gate**: Four-state information content doubled, and information per transistor increased from `0.250` to `0.333`. Nevertheless, critical delay increased from `3 ns` to `4.2 ns`, power increased from `350000 pW` to `450000 pW`, and area increased. The transition state added information but also added sensing/decode cost.

2. **OR gate**: Similar trend. Four-state effective information doubled, but critical delay and power increased. The binary OR remained faster and lower power.

3. **NOT gate**: Effective information per transistor remained the same (`0.5`), but four-state delay and power increased due to transition handling. The binary NOT was faster.

4. **XOR gate**: Four-state effective information doubled, and information per transistor increased from `0.167` to `0.250`. The four-state design still had higher critical delay and power than the binary design.

5. **Flip-flop**: Four-state toggle critical delay increased from `5 ns` to `11.2 ns`, a 2.24× increase, while power increased by 25%. The extra transition-state path was costly.

6. **Adder**: Four-state adder critical delay increased from `100 ns` to `126.2 ns`, power increased, and effective information increased modestly. The binary adder remained faster.

7. **Two-transistor inverter**: The binary two-transistor inverter has a critical delay of `2 ns` and one information bit. The four-state version has a critical delay of `3.2 ns` and two effective information bits. The transition states are phase/event markers derived from source and destination levels; they are not an independent stable data bit. This supports the conclusion that the rise/fall transition adds event information, but the underlying stable state remains binary.

8. **Event rise-count**: The four-state event counter has a critical delay of `9.6 ns` versus binary `14.0 ns`, and sustains about `1.04e8` events/s versus binary `7.14e7` events/s. It also uses less power (`0.45e-6` vs `0.8e-6` W). This is the first event-driven workload where the four-state design outperforms the binary design.

## Does the extra information exceed the cost?

For the evaluated primitive operations, the answer is **no**, not at the gate level.

The four-state logic gates did produce transition-state outputs such as `RISING` and `FALLING`. This is a real capability. However, ordinary Boolean operations such as AND, OR, NOT, XOR, and memory toggle are already well served by binary states. The transition information is often only needed to detect an event, not to compute a richer final Boolean function.

The added benefit therefore appears to be event representation and timing observability, not higher sustained throughput. The cost is:

- transition detection delay,
- transition duration measurement,
- direction decoding,
- extra storage/combinational complexity,
- power for sensing and transition handling,
- area for detection circuits.

In the benchmark, these costs outweighed the benefit for throughput, power, and area across the tested workloads.

## Conclusion

The experimental Event-Transition Logic (ETL) CPU does **not** demonstrate a net speedup over the binary CPU in the initial gate-level benchmark.

The key question was:

> Can a four-state AND, OR, memory cell, and flip-flop be built that outperform binary equivalents?

The initial answer is **no**, not for these primitive workloads. The `RISING` and `FALLING` states provide first-class transition information, but the sensing and processing overhead prevents a clear functional or performance advantage.

An Event-Transition Logic architecture may still be valuable for event-driven control, asynchronous logic, low-power event recognition, or noise-tolerant transition monitoring. However, for ordinary binary-style instruction throughput, the binary core remains more efficient in the evaluated model.

## Recommendation

The event-driven follow-up was implemented with event hold, edge detection, pulse-width detection, and sequence detection. The resulting rise-count benchmark showed that the four-state design outperformed the binary design in critical delay, throughput, and power. This supports using four-state transition logic for event-driven workloads, while ordinary binary-style datapath operations still favor the binary core.
