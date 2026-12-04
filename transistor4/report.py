"""Generate performance comparison graphs for the four-state benchmark."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


OUTPUT_DIR = Path(__file__).resolve().parent.parent / "outputs"


def _metric(results: list[Any], key: str, core: str) -> float:
    values = [getattr(result, key) for result in results if result.core == core]
    if not values:
        return 0.0
    return float(values[-1])


def generate_state_diagram() -> Path:
    fig, ax = plt.subplots(figsize=(7, 4))
    states = ["OFF", "RISING", "ON", "FALLING"]
    y_positions = {state: i * 1.2 for i, state in enumerate(states)}
    for state, y in y_positions.items():
        ax.add_patch(plt.Rectangle((0.05, y - 0.18), 0.9, 0.36, facecolor="#eef", edgecolor="black"))
        ax.text(0.12, y, state, ha="center", va="center", fontsize=12)
    ax.annotate("low -> high", (0.52, y_positions["OFF"] + 0.25), xytext=(0.62, y_positions["RISING"]), arrowprops={"arrowstyle": "->"})
    ax.annotate("high -> low", (0.52, y_positions["ON"]), xytext=(0.62, y_positions["FALLING"]), arrowprops={"arrowstyle": "->"})
    ax.set_xlim(0, 1)
    ax.set_ylim(-0.5, 3.2)
    ax.axis("off")
    path = OUTPUT_DIR / "state_machine.svg"
    fig.savefig(path, format="svg")
    plt.close(fig)
    return path


def generate_timing_diagrams() -> list[Path]:
    paths: list[Path] = []
    diagrams = [
        ("timing_rising.svg", ["OFF", "RISING", "ON"], 0),
        ("timing_falling.svg", ["ON", "FALLING", "OFF"], 1),
    ]
    for filename, labels, offset in diagrams:
        fig, ax = plt.subplots(figsize=(7, 3))
        ax.set_xlim(0, 4)
        ax.set_ylim(0, 1)
        ax.axis("off")
        for i, label in enumerate(labels):
            x = 0.4 + i * 0.9
            ax.add_patch(plt.Rectangle((x - 0.25, 0.25), 0.5, 0.5, facecolor="#efe", edgecolor="black"))
            ax.text(x, 0.5, label, ha="center", va="center", fontsize=12)
            if i < len(labels) - 1:
                ax.annotate("->", (x + 0.5, 0.5), (x + 0.8, 0.5), arrowprops={"arrowstyle": "->"})
        path = OUTPUT_DIR / filename
        fig.savefig(path, format="svg")
        plt.close(fig)
        paths.append(path)
    return paths


def generate_comparison_graphs(results: list[Any] | None = None) -> list[Path]:
    if results is None:
        from .benchmark import run_gate_benchmarks

        results = run_gate_benchmarks()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []

    def save(name: str, figure: plt.Figure) -> None:
        path = OUTPUT_DIR / name
        figure.savefig(path, format="png", dpi=160)
        paths.append(path)
        plt.close(figure)

    # Delay comparison.
    fig, ax = plt.subplots(figsize=(9, 5))
    workloads = sorted({r.workload for r in results})
    binary = [r for r in results if r.core == "binary"]
    four_state = [r for r in results if r.core == "four_state"]
    x = range(len(workloads))
    ax.bar([i - 0.2 for i in x], [r.critical_delay_s * 1e9 for r in binary], width=0.4, label="Binary")
    ax.bar([i + 0.2 for i in x], [r.critical_delay_s * 1e9 for r in four_state], width=0.4, label="Four-state")
    ax.set_xticks(list(x))
    ax.set_xticklabels(workloads, rotation=35, ha="right")
    ax.set_ylabel("Critical delay (ns)")
    ax.set_title("Binary vs Four-State Critical Delay")
    ax.legend()
    save("comparison_delay.png", fig)

    # Frequency comparison.
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar([i - 0.2 for i in x], [r.max_frequency_hz / 1e9 for r in binary], width=0.4, label="Binary")
    ax.bar([i + 0.2 for i in x], [r.max_frequency_hz / 1e9 for r in four_state], width=0.4, label="Four-state")
    ax.set_xticks(list(x))
    ax.set_xticklabels(workloads, rotation=35, ha="right")
    ax.set_ylabel("Maximum frequency (GHz)")
    ax.set_title("Binary vs Four-State Maximum Frequency")
    ax.legend()
    save("comparison_frequency.png", fig)

    # Throughput comparison.
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar([i - 0.2 for i in x], [r.throughput_ops_s / 1e9 for r in binary], width=0.4, label="Binary")
    ax.bar([i + 0.2 for i in x], [r.throughput_ops_s / 1e9 for r in four_state], width=0.4, label="Four-state")
    ax.set_xticks(list(x))
    ax.set_xticklabels(workloads, rotation=35, ha="right")
    ax.set_ylabel("Throughput (operations/s)")
    ax.set_title("Binary vs Four-State Throughput")
    ax.legend()
    save("comparison_throughput.png", fig)

    # Power comparison.
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar([i - 0.2 for i in x], [r.power_w * 1e12 for r in binary], width=0.4, label="Binary")
    ax.bar([i + 0.2 for i in x], [r.power_w * 1e12 for r in four_state], width=0.4, label="Four-state")
    ax.set_xticks(list(x))
    ax.set_xticklabels(workloads, rotation=35, ha="right")
    ax.set_ylabel("Power (pW)")
    ax.set_title("Binary vs Four-State Power")
    ax.legend()
    save("comparison_power.png", fig)

    # Effective information comparison.
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar([i - 0.2 for i in x], [r.effective_info_bits for r in binary], width=0.4, label="Binary")
    ax.bar([i + 0.2 for i in x], [r.effective_info_bits for r in four_state], width=0.4, label="Four-state")
    ax.set_xticks(list(x))
    ax.set_xticklabels(workloads, rotation=35, ha="right")
    ax.set_ylabel("Effective information bits")
    ax.set_title("Binary vs Four-State Effective Information")
    ax.legend()
    save("comparison_information.png", fig)

    # Info per transistor comparison.
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar([i - 0.2 for i in x], [r.info_per_transistor for r in binary], width=0.4, label="Binary")
    ax.bar([i + 0.2 for i in x], [r.info_per_transistor for r in four_state], width=0.4, label="Four-state")
    ax.set_xticks(list(x))
    ax.set_xticklabels(workloads, rotation=35, ha="right")
    ax.set_ylabel("Effective information bits/transistor")
    ax.set_title("Binary vs Four-State Effective Information per Transistor")
    ax.legend()
    save("comparison_info_per_transistor.png", fig)

    # Error rate comparison.
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar([i - 0.2 for i in x], [r.error_rate for r in binary], width=0.4, label="Binary")
    ax.bar([i + 0.2 for i in x], [r.error_rate for r in four_state], width=0.4, label="Four-state")
    ax.set_xticks(list(x))
    ax.set_xticklabels(workloads, rotation=35, ha="right")
    ax.set_ylabel("Error rate")
    ax.set_title("Binary vs Four-State Error Rate")
    ax.legend()
    save("comparison_error_rate.png", fig)

    # Summary table image-like text is not needed; return all generated paths.
    return sorted(paths)
