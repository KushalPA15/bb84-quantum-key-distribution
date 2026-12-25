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


GREEN, RED = "#2da44e", "#cf222e"


def plot_attack_scenarios(rows, path):
    """QBER versus interception probability, coloured by the final decision,
    next to Eve's agreement with the key before and after privacy
    amplification."""
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(12, 4.4))
    x = [r["eve_fraction"] for r in rows]
    ax.plot(x, [r["theory_qber"] for r in rows], color=GREY, linewidth=1.5,
            label="Theory: fraction / 4")
    ax.errorbar(x, [r["true_qber"] for r in rows],
                yerr=[r["margin_95"] for r in rows], fmt="none",
                ecolor=INK, capsize=3)
    for r in rows:
        ax.plot(r["eve_fraction"], r["true_qber"], "o", markersize=8,
                color=GREEN if r["accepted"] else RED)
    ax.plot([], [], "o", color=GREEN, label="Final key accepted")
    ax.plot([], [], "o", color=RED, label="Key rejected")
    ax.axhline(QBER_LIMIT, color=GREY, linestyle="--", linewidth=1.2)
    ax.text(0.0, QBER_LIMIT + 0.006, "11% limit", color=GREY, fontsize=10)
    ax.set_xlabel("Interception probability")
    ax.set_ylabel("QBER (whole sifted key)")
    ax.set_title("QBER rises with interception")
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    _percent_axis(ax, 0.32)
    ax.legend(frameon=False, loc="upper left", fontsize=9)

    done = [r for r in rows if r["eve_agreement_before_pa"] is not None]
    xs = [r["eve_fraction"] for r in done]
    ax2.plot(x, [r["theory_eve_agreement"] for r in rows], color=GREY,
             linewidth=1.5, label="Theory before PA")
    ax2.plot(xs, [r["eve_agreement_before_pa"] for r in done], "o",
             color=ORANGE, markersize=8, label="Before privacy amplification")
    after = [r for r in done if r["eve_agreement_after_pa"] is not None]
    ax2.plot([r["eve_fraction"] for r in after],
             [r["eve_agreement_after_pa"] for r in after], "s",
             color=BLUE, markersize=8, label="After privacy amplification")
    ax2.axhline(0.5, color=GREY, linestyle=":", linewidth=1.2)
    ax2.text(0.62, 0.465, "50% = pure guessing", color=GREY, fontsize=10)
    ax2.set_xlabel("Interception probability")
    ax2.set_ylabel("Eve's bits matching Alice's key")
    ax2.set_title("Hashing removes Eve's partial knowledge")
    ax2.xaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    ax2.yaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    ax2.set_ylim(0.4, 0.85)
    ax2.grid(axis="y", color="#e8e8e8", linewidth=0.8)
    ax2.legend(frameon=False, loc="upper left", fontsize=9)
    fig.tight_layout()
    _save(fig, path)


def plot_key_length(rows, path):
    """Key length after each stage versus the number of qubits sent."""
    fig, ax = plt.subplots(figsize=(6.6, 4.2))
    x = [r["qubits_sent"] for r in rows]
    for key, label, color in (("sifted_bits", "Sifted key", GREY),
                              ("bits_after_sample", "After QBER sample", ORANGE),
                              ("final_key_bits", "Final secure key", BLUE)):
        ax.plot(x, [r[key] for r in rows], "o-", color=color, label=label)
    ax.set_xlabel("Qubits sent")
    ax.set_ylabel("Key length (bits)")
    ax.set_title("Longer transmissions give a larger key share")
    ax.grid(color="#e8e8e8", linewidth=0.8)
    ax.legend(frameon=False, loc="upper left")
    _save(fig, path)


def plot_key_reduction(row, path):
    """Where the bits go for one run: a horizontal 'waterfall'."""
    steps = [
        ("Qubits sent", row["qubits_sent"]),
        ("Sifting (bases differ)", row["qubits_sent"] - row["sifted_bits"]),
        ("Public QBER sample", row["sample_bits"]),
        ("Eve's possible info n*h(Q)", row["eve_info_bound_bits"] or 0),
        ("Cascade parities revealed", row["ec_bits_revealed"] or 0),
        ("Safety margin", row["safety_margin_bits"] or 0),
    ]
    fig, ax = plt.subplots(figsize=(7.4, 4.2))
    level = row["qubits_sent"]
    labels, lefts, widths, colors = [], [], [], []
    for i, (name, value) in enumerate(steps):
        labels.append(name)
        if i == 0:
            lefts.append(0); widths.append(value); colors.append(GREY)
        else:
            value = min(value, level)
            level -= value
            lefts.append(level); widths.append(value); colors.append(ORANGE)
    labels.append("Final secure key")
    lefts.append(0); widths.append(row["final_key_bits"]); colors.append(BLUE)
    y = range(len(labels))[::-1]
    bars = ax.barh(list(y), widths, left=lefts, color=colors, height=0.6)
    ax.bar_label(bars, labels=[f"{w:.0f}" for w in widths], padding=3,
                 fontsize=9)
    ax.set_yticks(list(y), labels)
    ax.set_xlabel("Bits")
    ax.set_title(f"Key reduction for {row['qubits_sent']} qubits "
                 f"(QBER {row['sample_qber']:.1%})")
    ax.grid(axis="x", color="#e8e8e8", linewidth=0.8)
    ax.set_axisbelow(True)
    _save(fig, path)
