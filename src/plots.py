"""
plots.py - draws the circuit diagrams and charts and saves them as PNG files.
Only numbers produced by the experiments are plotted.
"""

import matplotlib
matplotlib.use("Agg")            # save to files without opening windows
import matplotlib.pyplot as plt

from bb84_protocol import QBER_LIMIT
from quantum_circuit import build_bb84_circuit, build_random_bit_circuit

BLUE, ORANGE, INK, GREY = "#257de0", "#f47230", "#191919", "#666666"
plt.rcParams.update({
    "font.size": 11, "axes.edgecolor": "#cccccc", "axes.labelcolor": GREY,
    "xtick.color": GREY, "ytick.color": GREY, "text.color": INK,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.titlelocation": "left", "axes.titleweight": "bold",
})


def _save(fig, path):
    fig.savefig(path, dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def _percent_axis(ax, top):
    ax.set_ylim(0, top)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    ax.grid(axis="y", color="#e8e8e8", linewidth=0.8)
    ax.set_axisbelow(True)


def draw_circuits(folder):
    """Save the main circuit diagrams."""
    circuits = {
        "01_quantum_random_bit": build_random_bit_circuit(),
        "02_same_basis_Z": build_bb84_circuit(1, 0, 0),
        "03_same_basis_X": build_bb84_circuit(1, 1, 1),
        "04_different_basis": build_bb84_circuit(1, 1, 0),
        "05_with_eve_wrong_basis": build_bb84_circuit(1, 1, 1, eve_basis=0),
        "06_with_eve_right_basis": build_bb84_circuit(1, 1, 1, eve_basis=1),
    }
    for name, circuit in circuits.items():
        _save(circuit.draw("mpl", style="iqp"), folder / f"{name}.png")


def plot_bases(rows, path):
    fig, axes = plt.subplots(2, 4, figsize=(11, 5.4), sharey=True)
    for i, row in enumerate(rows):
        ax = axes[i % 2, i // 2]
        bars = ax.bar(["0", "1"], [row["count_0"], row["count_1"]],
                      color=BLUE, width=0.55)
        ax.bar_label(bars, fontsize=10, color=INK, padding=2)
        same = row["alice_basis"] == row["bob_basis"]
        ax.set_title(f"{row['state_sent']} read in {row['bob_basis']} basis\n"
                     f"{'bases match' if same else 'bases differ'}",
                     fontsize=10)
        ax.set_ylim(0, 1200)
        ax.grid(axis="y", color="#e8e8e8", linewidth=0.8)
        ax.set_axisbelow(True)
    for ax in axes[:, 0]:
        ax.set_ylabel("Counts (1024 shots)")
    for ax in axes[1]:
        ax.set_xlabel("Bob's result")
    fig.tight_layout()
    _save(fig, path)


def plot_qber_comparison(rows, path):
    fig, ax = plt.subplots(figsize=(6.6, 4.2))
    bars = ax.bar([r["scenario"].replace(", ", ",\n") for r in rows],
                  [r["qber"] for r in rows],
                  yerr=[r["margin_95"] for r in rows],
                  color=BLUE, width=0.5, ecolor=INK, capsize=4)
    ax.bar_label(bars, labels=[f"{r['qber']:.1%}" for r in rows], padding=4)
    ax.axhline(QBER_LIMIT, color=GREY, linestyle="--", linewidth=1.2)
    ax.text(-0.35, QBER_LIMIT + 0.006, "11% security limit", color=GREY, fontsize=10)
    ax.set_ylabel("Error rate (QBER)")
    ax.set_title("Only the quantum channel reveals the listener")
    _percent_axis(ax, 0.35)
    _save(fig, path)


def _dots(ax, x, rows, key, color, label):
    ax.errorbar(x, [r[key] for r in rows], yerr=[r["margin_95"] for r in rows],
                fmt="o", markersize=7, color=color, capsize=3, label=label)


def plot_detection(rows, path):
    fig, ax = plt.subplots(figsize=(6.6, 4.2))
    x = [r["bits_compared"] for r in rows]
    ks = range(1, max(x) + 1)
    ax.plot(ks, [1 - 0.75 ** k for k in ks], color=GREY, linewidth=1.5,
            label="Theory: 1 - (3/4)^k")
    _dots(ax, x, rows, "measured", BLUE, "Simulated (500 trials each)")
    ax.set_xlabel("Number of key bits compared (k)")
    ax.set_ylabel("Chance of catching Eve")
    ax.set_title("Comparing about 20 bits is almost always enough")
    ax.set_xticks(x)
    _percent_axis(ax, 1.05)
    ax.legend(frameon=False, loc="lower right")
    _save(fig, path)


def plot_noise(rows, path):
    fig, ax = plt.subplots(figsize=(6.6, 4.2))
    for eve, color, name in ((True, ORANGE, "With Eve"), (False, BLUE, "No Eve")):
        part = [r for r in rows if r["eve_present"] == eve]
        x = [r["noise_level"] for r in part]
        ax.plot(x, [r["theory"] for r in part], color=color, linewidth=1.5,
                alpha=0.6)
        _dots(ax, x, part, "qber", color, f"{name} (line = theory)")
    ax.axhline(QBER_LIMIT, color=GREY, linestyle="--", linewidth=1.2)
    ax.text(0.0, QBER_LIMIT + 0.008, "11% security limit", color=GREY, fontsize=10)
    ax.set_xlabel("Channel noise level")
    ax.set_ylabel("Error rate (QBER)")
    ax.set_title("Noise causes errors too, so a limit is needed")
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    _percent_axis(ax, 0.48)
    ax.legend(frameon=False, loc="upper left", ncols=2, fontsize=10)
    _save(fig, path)


def plot_partial_eve(rows, path):
    fig, ax = plt.subplots(figsize=(6.6, 4.2))
    x = [r["fraction_intercepted"] for r in rows]
    ax.plot(x, [r["theory"] for r in rows], color=GREY, linewidth=1.5,
            label="Theory: fraction / 4")
    _dots(ax, x, rows, "qber", BLUE, "Simulated")
    ax.axhline(QBER_LIMIT, color=GREY, linestyle="--", linewidth=1.2)
    ax.text(0.62, QBER_LIMIT - 0.017, "11% security limit", color=GREY, fontsize=10)
    ax.set_xlabel("Share of qubits Eve intercepts")
    ax.set_ylabel("Error rate (QBER)")
    ax.set_title("A careful Eve can stay under the limit")
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    _percent_axis(ax, 0.32)
    ax.legend(frameon=False, loc="upper left")
    _save(fig, path)
