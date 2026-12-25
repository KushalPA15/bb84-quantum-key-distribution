"""Focused tests for the advanced BB84 security-simulator stages."""

import numpy as np
import pytest

from attacks import (
    max_undetected_fraction,
    theoretical_eve_guess_accuracy,
    theoretical_eve_knowledge,
    theoretical_qber,
)
from bb84_protocol import Transmission, calculate_qber, check_and_make_key
from error_correction import cascade_reconcile
from pipeline import QKDParameters, qber_upper_bound, run_qkd_session
from privacy_amplification import (
    amplify_privacy,
    secure_key_length,
    toeplitz_hash,
    toeplitz_matrix,
)
from quantum_circuit import build_bb84_circuit


def make_transmission(alice_bits, bob_bits, alice_bases=None, bob_bases=None):
    alice_bits = np.asarray(alice_bits, dtype=int)
    bob_bits = np.asarray(bob_bits, dtype=int)
    n = alice_bits.size
    if alice_bases is None:
        alice_bases = np.zeros(n, dtype=int)
    if bob_bases is None:
        bob_bases = np.zeros(n, dtype=int)
    return Transmission(
        alice_bits,
        np.asarray(alice_bases, dtype=int),
        np.asarray(bob_bases, dtype=int),
        bob_bits,
        np.full(n, -1, dtype=int),
    )


def test_basis_reconciliation_and_sifting_keep_only_matches():
    transmission = make_transmission(
        [0, 1, 1, 0],
        [0, 0, 1, 1],
        alice_bases=[0, 0, 1, 1],
        bob_bases=[0, 1, 1, 0],
    )

    assert transmission.matching.tolist() == [True, False, True, False]
    assert transmission.alice_key.tolist() == [0, 1]
    assert transmission.bob_key.tolist() == [0, 1]


@pytest.mark.parametrize(
    "alice,bob,message",
    [
        ([[0, 1]], [0, 1], "one-dimensional"),
        ([0, 1], [0], "same length"),
        ([0, 2], [0, 1], "only 0 and 1"),
        ([], [], "no bits"),
    ],
)
def test_qber_rejects_invalid_keys(alice, bob, message):
    with pytest.raises(ValueError, match=message):
        calculate_qber(alice, bob)


def test_public_sample_is_sorted_removed_and_reproducible():
    bits = np.tile([0, 1], 50)
    transmission = make_transmission(bits, bits)

    first = check_and_make_key(transmission, sample_size=20, seed=7)
    second = check_and_make_key(transmission, sample_size=20, seed=7)

    assert np.array_equal(first["sample_indices"], second["sample_indices"])
    assert np.all(first["sample_indices"][:-1] < first["sample_indices"][1:])
    assert len(first["alice_final_key"]) == 80
    assert first["sample_qber"] == 0
    assert first["accepted"]


def test_cascade_corrects_errors_and_counts_public_leakage():
    alice = np.tile([0, 1], 64)
    bob = alice.copy()
    bob[[3, 28, 67, 101]] ^= 1

    result = cascade_reconcile(
        alice, bob, qber_estimate=4 / len(alice), seed=19,
        passes=6, verification_bits=16,
    )

    assert result.errors_before == 4
    assert result.errors_after == 0
    assert result.success and result.verified
    assert np.array_equal(result.alice_key, result.bob_key_after)
    assert result.bits_revealed >= result.verification_bits
    assert result.bits_revealed == (
        result.parity_checks
        + result.binary_search_steps
        + result.verification_bits
    )


def test_cascade_verification_detects_uncorrected_even_error_pair():
    alice = np.zeros(16, dtype=int)
    bob = alice.copy()
    bob[[0, 1]] = 1

    result = cascade_reconcile(
        alice, bob, qber_estimate=0.1, seed=0,
        passes=1, verification_bits=8,
    )

    assert result.errors_after == 2
    assert not result.verified
    assert not result.success


def test_toeplitz_matrix_is_diagonal_constant_and_seeded():
    first = toeplitz_matrix(12, 5, seed=31)
    second = toeplitz_matrix(12, 5, seed=31)
    different = toeplitz_matrix(12, 5, seed=32)

    assert np.array_equal(first, second)
    assert np.array_equal(first[1:, 1:], first[:-1, :-1])
    assert not np.array_equal(first, different)


def test_toeplitz_hash_is_reproducible_and_has_requested_length():
    key = np.tile([0, 1, 1, 0], 16)

    first = toeplitz_hash(key, n_out=20, seed=44)
    second = toeplitz_hash(key, n_out=20, seed=44)

    assert len(first) == 20
    assert np.array_equal(first, second)
    assert set(first).issubset({0, 1})


def test_privacy_amplification_reduces_matching_keys():
    key = np.tile([0, 1], 128)
    expected_length, details = secure_key_length(
        len(key), qber=0.0, leaked_bits=32, epsilon=0.25,
    )

    result = amplify_privacy(
        key, key, qber=0.0, leaked_bits=32, seed=52, epsilon=0.25,
    )

    assert expected_length == len(key) - 32 - 4
    assert result.output_length == expected_length
    assert result.output_length < result.input_length
    assert result.keys_match
    assert details["leaked_bits"] == 32


@pytest.mark.parametrize(
    "call",
    [
        lambda: toeplitz_matrix(4, 5, 1),
        lambda: toeplitz_hash([0, 2, 1], 2, 1),
        lambda: amplify_privacy([], [], 0.0, 0, 1),
        lambda: amplify_privacy([0, 1], [0, 1], 0.0, 0, -1),
    ],
)
def test_privacy_amplification_rejects_invalid_inputs(call):
    with pytest.raises((TypeError, ValueError)):
        call()


def test_attack_theory_matches_bb84_expectations():
    assert theoretical_qber(0.0) == 0.0
    assert theoretical_qber(1.0) == 0.25
    assert theoretical_qber(0.0, noise_level=0.2) == 0.1
    assert theoretical_eve_knowledge(1.0) == 0.75
    assert theoretical_eve_guess_accuracy(0.0) == 0.5
    assert max_undetected_fraction(0.11, 0.0) == pytest.approx(0.44)


def test_wilson_qber_bound_is_conservative_and_sample_sensitive():
    short_sample = qber_upper_bound(0.0, sample_size=20)
    long_sample = qber_upper_bound(0.0, sample_size=200)

    assert 0 < long_sample < short_sample <= 0.5
    assert qber_upper_bound(0.1, sample_size=200) > 0.1


def test_pipeline_is_reproducible_and_produces_identical_final_keys():
    rng = np.random.default_rng(61)
    bits = rng.integers(0, 2, 1000)
    transmission = make_transmission(bits, bits)
    params = QKDParameters(
        n_qubits=1000, sample_fraction=0.2, seed=62, epsilon=1e-6,
    )

    first = run_qkd_session(params, transmission)
    second = run_qkd_session(params, transmission)

    assert first.accepted and second.accepted
    assert first.summary() == second.summary()
    assert np.array_equal(first.sample_indices, second.sample_indices)
    assert np.array_equal(first.final_alice_key, second.final_alice_key)
    assert np.array_equal(first.final_alice_key, first.final_bob_key)


def test_pipeline_rejects_a_channel_with_certain_errors():
    alice = np.tile([0, 1], 100)
    transmission = make_transmission(alice, 1 - alice)
    params = QKDParameters(n_qubits=200, sample_fraction=0.2, seed=70)

    result = run_qkd_session(params, transmission)

    assert result.detected
    assert not result.accepted
    assert result.sample_qber == 1.0
    assert result.reconciliation is None
    assert result.final_key_length == 0


@pytest.mark.parametrize(
    "kwargs",
    [
        {"n_qubits": 19},
        {"sample_fraction": 0.0},
        {"qber_threshold": 0.6},
        {"cascade_passes": True},
        {"cascade_passes": 11},
        {"epsilon": 1.0},
    ],
)
def test_pipeline_parameters_reject_invalid_values(kwargs):
    with pytest.raises(ValueError):
        QKDParameters(**kwargs).validate()


@pytest.mark.parametrize(
    "args",
    [
        (2, 0, 0, None),
        (0, -1, 0, None),
        (0, 0, 3, None),
        (0, 0, 0, False),
    ],
)
def test_circuit_builder_rejects_invalid_bits_and_bases(args):
    with pytest.raises(ValueError):
        build_bb84_circuit(*args)
