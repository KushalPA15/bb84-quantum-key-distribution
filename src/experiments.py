"""
experiments.py - the six experiments. Each function returns plain numbers;
main.py saves them and plots.py draws them.
"""

import numpy as np

from bb84_protocol import (
    calculate_qber, check_and_make_key, send_qubits, xor_with_key,
)
from quantum_circuit import build_bb84_circuit
from simulator import run_counts

STATE_NAMES = {(0, 0): "|0>", (1, 0): "|1>", (0, 1): "|+>", (1, 1): "|->"}


def error_margin(rate, n):
    """Half-width of a 95% confidence interval for a measured rate."""
    return 1.96 * float(np.sqrt(rate * (1 - rate) / n))


def experiment_1_bases(seed, shots=1024):
    """What does Bob see for every state and every measuring basis?"""
    rows = []
    for i, ((bit, basis), name) in enumerate(STATE_NAMES.items()):
        for bob_basis in (0, 1):
            counts = run_counts(build_bb84_circuit(bit, basis, bob_basis),
                                shots, seed + 10 * i + bob_basis)
            rows.append({
                "state_sent": name,
                "alice_basis": "ZX"[basis],
                "bob_basis": "ZX"[bob_basis],
                "count_0": counts.get("0", 0),
                "count_1": counts.get("1", 0),
                "prob_0": counts.get("0", 0) / shots,
                "prob_1": counts.get("1", 0) / shots,
            })
    return rows


def _summarise(name, t):
    a, b, e = t.alice_key, t.bob_key, t.eve_key
    qber = calculate_qber(a, b)
    seen = e >= 0
    return {
        "scenario": name,
        "qubits_sent": len(t.alice_bits),
        "sifted_bits": len(a),
        "sifted_fraction": len(a) / len(t.alice_bits),
        "errors": int(np.sum(a != b)),
        "qber": qber,
        "margin_95": error_margin(qber, len(a)),
        "eve_correct": float(np.mean(e[seen] == a[seen])) if seen.any() else None,
    }


def experiment_2_no_eve(seed, n=2000, message="Meet at 5 pm"):
    """Perfect channel, nobody listening: make a key and use it."""
    t = send_qubits(n, seed)
    summary = _summarise("Quantum channel, no Eve", t)
    check = check_and_make_key(t, sample_size=200, seed=seed)
    encrypted = xor_with_key(message.encode(), check["alice_final_key"])
    decrypted = xor_with_key(encrypted, check["bob_final_key"]).decode()
    summary.update({
        "sample_qber": check["sample_qber"],
        "accepted": check["accepted"],
        "final_key_bits": len(check["alice_final_key"]),
        "keys_identical": bool(np.array_equal(check["alice_final_key"],
                                              check["bob_final_key"])),
        "key_first_32": "".join(map(str, check["alice_final_key"][:32])),
        "message": message,
        "encrypted_hex": encrypted.hex(),
        "decrypted": decrypted,
    })
    return summary, t


def experiment_3_full_eve(seed, n=2000):
    """Eve intercepts every qubit. Theory: QBER = 25%, Eve knows 75%."""
    t = send_qubits(n, seed, eve_fraction=1.0)
    summary = _summarise("Quantum channel, Eve on every qubit", t)
    check = check_and_make_key(t, sample_size=200, seed=seed)
    summary.update({"sample_qber": check["sample_qber"],
                    "accepted": check["accepted"]})
    return summary


def classical_channel_baseline(seed, n=2000):
    """The same attack on ordinary bits: Eve copies them and nobody notices."""
    alice = np.random.default_rng(seed).integers(0, 2, n)
    eve = alice.copy()       # a classical bit can be read without changing it
    bob = alice.copy()
    return {"scenario": "Classical channel, Eve copies", "qubits_sent": 0,
            "sifted_bits": n, "sifted_fraction": None,
            "errors": int(np.sum(alice != bob)),
            "qber": calculate_qber(alice, bob), "margin_95": 0.0,
            "eve_correct": float(np.mean(eve == alice))}


def experiment_4_detection(seed, sizes=(1, 2, 4, 6, 8, 10, 15, 20), trials=500):
    """How many bits must be compared to catch Eve (perfect channel)?

    One error in the sample is enough. Theory: 1 - (3/4)^k for k bits.
    Every trial uses fresh bits that no other trial uses.
    """
    bits_needed = trials * sum(sizes)
    t = send_qubits(int(bits_needed * 2.1), seed, eve_fraction=1.0)
    wrong = t.alice_key != t.bob_key
    rows, start = [], 0
    for k in sizes:
        block = wrong[start:start + trials * k].reshape(trials, k)
        start += trials * k
        caught = float(np.mean(block.any(axis=1)))
        rows.append({"bits_compared": k, "trials": trials,
                     "times_caught": int(block.any(axis=1).sum()),
                     "measured": caught, "theory": 1 - 0.75 ** k,
                     "margin_95": error_margin(caught, trials)})
    return rows


def experiment_5_noise(seed, levels=(0, .05, .10, .15, .20, .25, .30), n=2000):
    """Can we tell a noisy channel from an eavesdropper?
    Theory: p/2 without Eve and 1/4 + p/4 with Eve, for noise level p."""
    rows = []
    for i, p in enumerate(levels):
        for eve in (0, 1):
            t = send_qubits(n, seed + 100 * i + 50 * eve, eve_fraction=eve,
                            noise_level=p)
            qber = calculate_qber(t.alice_key, t.bob_key)
            rows.append({"noise_level": p, "eve_present": bool(eve),
                         "sifted_bits": len(t.alice_key), "qber": qber,
                         "theory": 0.25 + p / 4 if eve else p / 2,
                         "margin_95": error_margin(qber, len(t.alice_key))})
    return rows


def experiment_6_partial_eve(seed, fractions=(0, .2, .4, .6, .8, 1.0), n=2000):
    """Eve listens to only some qubits to stay hidden. Theory: fraction / 4."""
    rows = []
    for i, f in enumerate(fractions):
        t = send_qubits(n, seed + 100 * i, eve_fraction=f)
        a, e = t.alice_key, t.eve_key
        qber = calculate_qber(a, t.bob_key)
        rows.append({"fraction_intercepted": f, "sifted_bits": len(a),
                     "qber": qber, "theory": f / 4,
                     "margin_95": error_margin(qber, len(a)),
                     # share of the key Eve read AND got right
                     "eve_read_correctly": float(np.mean(e == a))})
    return rows
