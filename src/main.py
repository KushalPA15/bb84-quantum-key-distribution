"""
main.py - runs the whole project.

    python src/main.py

It runs the six experiments, prints the results, and saves every diagram,
chart, table and log inside the outputs folder.
"""

import csv
import json
import platform
from importlib.metadata import version
from pathlib import Path

import experiments as ex
import plots

SEED = 2026
OUT = Path(__file__).resolve().parent.parent / "outputs"
log_lines = []


def log(text=""):
    print(text)
    log_lines.append(text)


def save_csv(name, rows):
    path = OUT / "measurement_results" / f"{name}.csv"
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def main():
    for sub in ("circuit_diagrams", "measurement_results", "charts",
                "experiment_logs"):
        (OUT / sub).mkdir(parents=True, exist_ok=True)
    charts = OUT / "charts"

    log("BB84 QUANTUM KEY DISTRIBUTION - EXPERIMENT LOG")
    log(f"Python {platform.python_version()} | Qiskit {version('qiskit')} | "
        f"Aer {version('qiskit-aer')} | seed {SEED}")

    plots.draw_circuits(OUT / "circuit_diagrams")

    log("\nEXPERIMENT 1: every state read in both bases (1024 shots each)")
    bases = ex.experiment_1_bases(SEED)
    for r in bases:
        log(f"  {r['state_sent']} read in {r['bob_basis']}:  "
            f"0 -> {r['count_0']:4d}   1 -> {r['count_1']:4d}")
    save_csv("exp1_bases", bases)
    plots.plot_bases(bases, charts / "exp1_measurement_histograms.png")

    log("\nEXPERIMENT 2: no eavesdropper")
    no_eve, t = ex.experiment_2_no_eve(SEED + 1000)
    log("  First 10 qubits:  Alice bit | Alice basis | Bob basis | Bob bit | kept?")
    for i in range(10):
        log(f"    {i + 1:2d}:  {t.alice_bits[i]} | {'ZX'[t.alice_bases[i]]} | "
            f"{'ZX'[t.bob_bases[i]]} | {t.bob_bits[i]} | "
            f"{'keep' if t.matching[i] else 'drop'}")
    log(f"  Sent {no_eve['qubits_sent']}, kept {no_eve['sifted_bits']} "
        f"({no_eve['sifted_fraction']:.1%}), errors {no_eve['errors']}, "
        f"QBER {no_eve['qber']:.2%}")
    log(f"  Key accepted: {no_eve['accepted']}, final key "
        f"{no_eve['final_key_bits']} bits, identical: {no_eve['keys_identical']}")
    log(f"  First 32 key bits: {no_eve['key_first_32']}")
    log(f"  Message '{no_eve['message']}' -> {no_eve['encrypted_hex']} -> "
        f"'{no_eve['decrypted']}'")

    log("\nEXPERIMENT 3: Eve intercepts every qubit")
    eve = ex.experiment_3_full_eve(SEED + 2000)
    log(f"  Kept {eve['sifted_bits']}, errors {eve['errors']}, "
        f"QBER {eve['qber']:.2%} +/- {eve['margin_95']:.2%} (theory 25%)")
    log(f"  Eve read {eve['eve_correct']:.1%} of the key correctly (theory 75%)")
    log(f"  Sample of 200 bits: QBER {eve['sample_qber']:.1%}, "
        f"key accepted: {eve['accepted']}")
    classical = ex.classical_channel_baseline(SEED + 2500)
    log(f"  Classical comparison: Eve reads {classical['eve_correct']:.0%}, "
        f"errors {classical['errors']} -> nobody notices")
    comparison = [{k: r[k] for k in classical} for r in (classical, no_eve, eve)]
    save_csv("exp2_exp3_comparison", comparison)
    plots.plot_qber_comparison(comparison, charts / "exp3_qber_comparison.png")

    log("\nEXPERIMENT 4: how many bits are needed to catch Eve?")
    detection = ex.experiment_4_detection(SEED + 3000)
    for r in detection:
        log(f"  {r['bits_compared']:2d} bits: caught {r['times_caught']}/"
            f"{r['trials']} = {r['measured']:.1%} (theory {r['theory']:.1%})")
    save_csv("exp4_detection", detection)
    plots.plot_detection(detection, charts / "exp4_detection_probability.png")

    log("\nEXPERIMENT 5: noisy channel")
    noise = ex.experiment_5_noise(SEED + 4000)
    for r in noise:
        log(f"  noise {r['noise_level']:.0%}, Eve {'yes' if r['eve_present'] else 'no '}: "
            f"QBER {r['qber']:.1%} (theory {r['theory']:.1%})")
    save_csv("exp5_noise", noise)
    plots.plot_noise(noise, charts / "exp5_noise_vs_eve.png")

    log("\nEXPERIMENT 6: Eve intercepts only some qubits")
    partial = ex.experiment_6_partial_eve(SEED + 6000)
    for r in partial:
        log(f"  {r['fraction_intercepted']:.0%} intercepted: QBER {r['qber']:.1%} "
            f"(theory {r['theory']:.1%}), Eve read "
            f"{r['eve_read_correctly']:.1%} of the key correctly")
    save_csv("exp6_partial_eve", partial)
    plots.plot_partial_eve(partial, charts / "exp6_partial_interception.png")

    summary = {"seed": SEED, "exp1": bases, "exp2": no_eve, "exp3": eve,
               "classical": classical, "exp4": detection, "exp5": noise,
               "exp6": partial}
    with open(OUT / "measurement_results" / "all_results.json", "w",
              encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    with open(OUT / "experiment_logs" / "experiment_log.txt", "w",
              encoding="utf-8") as f:
        f.write("\n".join(log_lines) + "\n")
    print(f"\nDone. All outputs are saved in: {OUT}")


if __name__ == "__main__":
    main()
