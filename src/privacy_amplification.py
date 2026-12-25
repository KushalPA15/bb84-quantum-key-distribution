"""
privacy_amplification.py - shrink the reconciled key so Eve's partial
knowledge about it becomes (almost) useless.

After error correction Alice and Bob hold the same key, but Eve may know
part of it: from intercepting qubits, and from the parities revealed during
error correction. Privacy amplification compresses the key with a randomly
chosen *universal hash function*. Each output bit is the XOR (parity) of many
input bits, so Eve must know ALL of those input bits to learn the output bit.

Hash family used here: Toeplitz matrices over GF(2) (bits, arithmetic mod 2).
A Toeplitz matrix is constant along every diagonal, so an m x n matrix is
fully described by only n + m - 1 random bits. Random Toeplitz matrices form
a 2-universal hash family, which is what the Leftover Hash Lemma needs.

How long can the final key be? (asymptotic, educational estimate)

    final_length = n * (1 - h(QBER)) - leaked_bits - safety_margin

    n              reconciled key length
    h(QBER)        binary entropy: an upper bound (per bit, for many bits) on
                   what Eve can know from the quantum channel in BB84
    leaked_bits    bits revealed during error correction (public parities)
    safety_margin  2 * log2(1 / epsilon), the Leftover Hash Lemma penalty

This is the Shor-Preskill style formula for large keys. It ignores
finite-key statistics, so it is NOT a proof of security for these short
simulated keys.
"""

from dataclasses import dataclass

import numpy as np


def binary_entropy(p):
    """h(p) = -p log2 p - (1-p) log2(1-p); h(0) = h(1) = 0, h(0.5) = 1."""
    if not isinstance(p, (int, float, np.integer, np.floating)) \
            or isinstance(p, bool) or not np.isfinite(p) \
            or not 0.0 <= p <= 1.0:
        raise ValueError(f"Probability must be between 0 and 1, got {p}.")
    if p in (0.0, 1.0):
        return 0.0
    return float(-p * np.log2(p) - (1 - p) * np.log2(1 - p))


def _check_bits(key, name="key"):
    key = np.asarray(key)
    if key.ndim != 1:
        raise ValueError(f"{name} must be a one-dimensional array of bits.")
    if key.size and not np.isin(key, (0, 1)).all():
        raise ValueError(f"{name} must contain only 0 and 1.")
    return key.astype(np.uint8)


def toeplitz_matrix(n_in, n_out, seed):
    """Build a random n_out x n_in Toeplitz matrix of bits.

    T[i, j] = s[i - j + n_in - 1], where s holds n_in + n_out - 1 random
    bits, so every diagonal is constant. The seed is the public random
    choice of hash function; Alice and Bob must use the same one.
    """
    if any(not isinstance(value, (int, np.integer)) or isinstance(value, bool)
           for value in (n_in, n_out)):
        raise TypeError("Matrix dimensions must be integers.")
    if n_in < 1 or n_out < 1:
        raise ValueError("Matrix dimensions must be at least 1.")
    if n_out > n_in:
        raise ValueError("Privacy amplification must not lengthen the key.")
    if not isinstance(seed, (int, np.integer)) or isinstance(seed, bool) \
            or seed < 0:
        raise ValueError("seed must be a non-negative integer.")
    s = np.random.default_rng(seed).integers(0, 2, n_in + n_out - 1,
                                             dtype=np.uint8)
    rows = np.arange(n_out)[:, None]
    cols = np.arange(n_in)[None, :]
    return s[rows - cols + n_in - 1]


def toeplitz_hash(key, n_out, seed):
    """Hash a bit array down to n_out bits: output = (T @ key) mod 2."""
    key = _check_bits(key)
    if key.size == 0:
        raise ValueError("Cannot hash an empty key.")
    matrix = toeplitz_matrix(key.size, n_out, seed)
    # int64 avoids overflow when summing many uint8 products
    return (matrix.astype(np.int64) @ key.astype(np.int64)) % 2


def secure_key_length(n, qber, leaked_bits, epsilon=1e-10):
    """Asymptotic estimate of how many bits survive privacy amplification.

    Returns (final_length, details_dict). final_length is 0 when nothing
    can be kept.
    """
    if any(not isinstance(value, (int, np.integer)) or isinstance(value, bool)
           for value in (n, leaked_bits)):
        raise TypeError("n and leaked_bits must be integers.")
    if n < 0 or leaked_bits < 0:
        raise ValueError("Lengths must not be negative.")
    if not isinstance(qber, (int, float, np.integer, np.floating)) \
            or isinstance(qber, bool) or not np.isfinite(qber) \
            or not 0.0 <= qber <= 0.5:
        raise ValueError("qber must be a finite number from 0 to 0.5.")
    if not isinstance(epsilon, (int, float, np.integer, np.floating)) \
            or isinstance(epsilon, bool) or not np.isfinite(epsilon) \
            or not 0.0 < epsilon < 1.0:
        raise ValueError("epsilon must be between 0 and 1.")
    eve_quantum_info = n * binary_entropy(qber)
    margin = 2 * np.log2(1 / epsilon)
    raw = n - eve_quantum_info - leaked_bits - margin
    return max(0, int(np.floor(raw))), {
        "eve_info_bound_bits": float(eve_quantum_info),
        "leaked_bits": int(leaked_bits),
        "safety_margin_bits": float(margin),
    }


@dataclass
class AmplificationResult:
    input_length: int
    output_length: int
    alice_key: np.ndarray            # final key (empty if nothing survived)
    bob_key: np.ndarray
    eve_info_bound_bits: float       # n * h(QBER)
    leaked_bits: int                 # from error correction
    safety_margin_bits: float
    hash_seed: int
    # Simulation-only measurement: share of key bits Eve guesses correctly
    eve_agreement_before: float | None = None
    eve_agreement_after: float | None = None

    @property
    def compression_ratio(self):
        return self.output_length / self.input_length if self.input_length else 0.0

    @property
    def keys_match(self):
        return bool(np.array_equal(self.alice_key, self.bob_key))


def amplify_privacy(alice_key, bob_key, qber, leaked_bits, seed,
                    epsilon=1e-10, eve_guess=None):
    """Apply Toeplitz hashing to Alice's and Bob's reconciled keys.

    eve_guess : optional bit array, Eve's best guess of the reconciled key
                (simulation only). Used to MEASURE how much she still knows
                after hashing; a real Alice and Bob never have this.
    """
    alice_key, bob_key = _check_bits(alice_key, "alice_key"), \
        _check_bits(bob_key, "bob_key")
    if alice_key.size != bob_key.size:
        raise ValueError("Alice's and Bob's keys must have the same length.")
    n = alice_key.size
    if n == 0:
        raise ValueError("Cannot amplify an empty key.")
    if not isinstance(seed, (int, np.integer)) or isinstance(seed, bool) \
            or seed < 0:
        raise ValueError("seed must be a non-negative integer.")
    length, details = secure_key_length(n, qber, leaked_bits, epsilon)

    empty = np.array([], dtype=np.int64)
    if length == 0:
        a_out = b_out = empty
    else:
        a_out = toeplitz_hash(alice_key, length, seed)
        b_out = toeplitz_hash(bob_key, length, seed)

    result = AmplificationResult(n, length, a_out, b_out, hash_seed=seed,
                                 **details)
    if eve_guess is not None and n:
        eve_guess = _check_bits(eve_guess, "eve_guess")
        if eve_guess.size != n:
            raise ValueError("eve_guess must have the same length as the key.")
        result.eve_agreement_before = float(np.mean(eve_guess == alice_key))
        if length:
            eve_out = toeplitz_hash(eve_guess, length, seed)
            result.eve_agreement_after = float(np.mean(eve_out == a_out))
    return result
