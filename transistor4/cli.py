"""Command-line interface for the Event-Transition Logic CPU simulator."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .benchmark import run_gate_benchmarks
from .report import generate_comparison_graphs, generate_state_diagram, generate_timing_diagrams


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Four-state transistor-level logic and CPU simulator")
    parser.add_argument("--benchmark", action="store_true", help="Run the gate benchmark suite")
    parser.add_argument("--graphs", action="store_true", help="Generate performance comparison graphs")
    parser.add_argument("--diagrams", action="store_true", help="Generate state and timing diagrams")
    parser.add_argument("--json", action="store_true", help="Print benchmark results as JSON")
    args = parser.parse_args(argv)

    if args.benchmark or args.json:
        results = run_gate_benchmarks()
        if args.json:
            print(json.dumps([r.as_dict() for r in results], indent=2))
        else:
            for result in results:
                print(result.as_dict())
        return 0

    if args.graphs:
        paths = generate_comparison_graphs()
        for path in paths:
            print(path)
        return 0

    if args.diagrams:
        paths = [generate_state_diagram(), *generate_timing_diagrams()]
        for path in paths:
            print(path)
        return 0

    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
