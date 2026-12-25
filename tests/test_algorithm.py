"""Tests for running circuits and for the BB84 steps."""

import numpy as np
import pytest

from bb84_protocol import (
    calculate_qber, check_and_make_key, send_qubits, xor_with_key,
)
from quantum_circuit import build_bb84_circuit
from simulator import quantum_random_bits, run_counts


def test_same_basis_is_always_correct(record):
    correct = sum(run_counts(build_bb84_circuit(b, s, s), 200, 1).get(str(b), 0)
                  for b in (0, 1) for s in (0, 1))
    record("Circuit execution: matching bases always give Alice's bit",
           "4 states x 200 shots", "800 of 800", f"{correct} of 800",
           correct == 800)


def test_different_basis_is_random(record):
    counts = run_counts(build_bb84_circuit(0, 1, 0), 10000, 2)
    share = counts["0"] / 10000
    record("Measurement: wrong basis gives a random result",
           "|+> read in Z, 10000 shots", "50% +/- 2.5%", f"{share:.1%} zeros",
           abs(share - 0.5) < 0.025)


def test_random_bits_are_balanced(record):
    share = quantum_random_bits(10000, 3).mean()
    record("Simulator output: quantum random bits are balanced", "10000 bits",
           "50% +/- 2.5%", f"{share:.1%} ones", abs(share - 0.5) < 0.025)


def test_same_seed_repeats(record):
    a, b = send_qubits(200, 4, 0.5), send_qubits(200, 4, 0.5)
    same = np.array_equal(a.bob_bits, b.bob_bits)
    record("Reproducibility: same seed gives same result", "seed 4, twice",
           "identical", "identical" if same else "different", same)


def test_qber_formula(record):
    q = calculate_qber(np.array([0, 1, 1, 0]), np.array([0, 1, 0, 0]))
    record("Algorithm: QBER calculation", "0110 vs 0100", "0.25", q, q == 0.25)


def test_one_time_pad(record):
    key = quantum_random_bits(64, 5)
    out = xor_with_key(xor_with_key(b"quantum", key), key)
    record("Algorithm: encrypt then decrypt", "'quantum'", "'quantum'",
           repr(out.decode()), out == b"quantum")


def test_short_key_is_refused(record):
    with pytest.raises(ValueError):
        xor_with_key(b"quantum", np.array([1, 0, 1]))
    record("Algorithm: key shorter than message is refused", "3-bit key",
           "ValueError", "ValueError", True)


def test_sampled_bits_are_removed(record):
    t = send_qubits(400, 6)
    out = check_and_make_key(t, 50, 6)
    want, got = len(t.alice_key) - 50, len(out["alice_final_key"])
    record("Algorithm: publicly compared bits leave the key",
           f"{len(t.alice_key)} sifted, 50 compared", want, got, want == got)
