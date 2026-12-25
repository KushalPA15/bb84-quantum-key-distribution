"""
bb84_protocol.py - the BB84 quantum key distribution protocol.

1. Alice picks random bits and random bases and sends the qubits.
2. Eve may intercept some of them.
3. Bob measures in random bases.
4. Sifting: Alice and Bob keep only positions where their bases match.
5. They reveal some kept bits and count errors (the QBER).
6. If the QBER is too high they throw the key away.
"""

from dataclasses import dataclass

import numpy as np

from quantum_circuit import build_bb84_circuit
from simulator import quantum_random_bits, run_single_shots

# Above about 11% errors BB84 cannot be proven secure with the standard
# method (Shor and Preskill, 2000), so Alice and Bob give up.
QBER_LIMIT = 0.11


@dataclass
class Transmission:
    """Everything that happened while sending n qubits."""
    alice_bits: np.ndarray
    alice_bases: np.ndarray
    bob_bases: np.ndarray
    bob_bits: np.ndarray
    eve_bits: np.ndarray      # -1 where Eve did not intercept

    @property
    def matching(self):
        """True at positions where Alice and Bob used the same basis."""
        return self.alice_bases == self.bob_bases

    @property
    def alice_key(self):
        return self.alice_bits[self.matching]

    @property
    def bob_key(self):
        return self.bob_bits[self.matching]

    @property
    def eve_key(self):
        return self.eve_bits[self.matching]


def validate_inputs(n, seed, eve_fraction=0.0, noise_level=0.0):
    """Raise a clear ValueError/TypeError for impossible simulation settings,
    instead of letting Qiskit or numpy fail later with a confusing message."""
    if isinstance(n, bool) or not isinstance(n, (int, np.integer)):
        raise TypeError(f"Number of qubits must be an integer, got {n!r}.")
    if n < 1:
        raise ValueError(f"Number of qubits must be at least 1, got {n}.")
    if isinstance(seed, bool) or not isinstance(seed, (int, np.integer)):
        raise TypeError(f"Seed must be an integer, got {seed!r}.")
    if seed < 0:
        raise ValueError(f"Seed must not be negative, got {seed}.")
    for name, value in (("eve_fraction", eve_fraction),
                        ("noise_level", noise_level)):
        if not isinstance(value, (int, float, np.integer, np.floating)) \
                or isinstance(value, bool) or not 0.0 <= value <= 1.0:
            raise ValueError(f"{name} must be a number between 0 and 1, "
                             f"got {value!r}.")


def send_qubits(n, seed, eve_fraction=0.0, noise_level=0.0):
    """Send n qubits, each in its own quantum circuit.

    eve_fraction : share of the qubits Eve intercepts (0 = none, 1 = all)
    noise_level  : strength of the channel noise (0 = perfect channel)
    """
    validate_inputs(n, seed, eve_fraction, noise_level)
    # Each use of randomness gets a different seed, so they are independent.
    alice_bits = quantum_random_bits(n, seed + 1)
    alice_bases = quantum_random_bits(n, seed + 2)
    bob_bases = quantum_random_bits(n, seed + 3)
    eve_bases = quantum_random_bits(n, seed + 4)
    eve_listens = np.random.default_rng(seed + 5).random(n) < eve_fraction

    circuits = [
        build_bb84_circuit(
            alice_bits[i], alice_bases[i], bob_bases[i],
            eve_bases[i] if eve_listens[i] else None,
        )
        for i in range(n)
    ]
    outcomes = run_single_shots(circuits, seed + 6, noise_level)

    bob_bits = np.zeros(n, dtype=int)
    eve_bits = np.full(n, -1)
    for i, outcome in enumerate(outcomes):
        parts = outcome.split()          # "bob" or "bob eve"
        bob_bits[i] = int(parts[0])
        if len(parts) == 2:
            eve_bits[i] = int(parts[1])

    return Transmission(alice_bits, alice_bases, bob_bases, bob_bits, eve_bits)


def calculate_qber(alice_key, bob_key):
    """QBER = quantum bit error rate = wrong bits / compared bits."""
    alice = np.asarray(alice_key)
    bob = np.asarray(bob_key)
    if alice.ndim != 1 or bob.ndim != 1:
        raise ValueError("Keys must be one-dimensional.")
    if alice.size != bob.size:
        raise ValueError("Alice's and Bob's keys must have the same length.")
    if alice.size == 0:
        raise ValueError("Cannot calculate QBER: there are no bits to compare.")
    if not np.isin(alice, (0, 1)).all() or not np.isin(bob, (0, 1)).all():
        raise ValueError("Keys must contain only 0 and 1.")
    return float(np.mean(alice != bob))


def check_and_make_key(transmission, sample_size, seed, qber_limit=QBER_LIMIT):
    """Reveal a random sample, estimate the QBER, then accept or reject.

    Revealed bits are public, so they are removed from the final key.
    qber_limit : the key is rejected when the sample QBER is above this.
    """
    alice_key, bob_key = transmission.alice_key, transmission.bob_key
    if not isinstance(sample_size, (int, np.integer)) \
            or isinstance(sample_size, bool):
        raise TypeError("sample_size must be an integer.")
    if sample_size < 1:
        raise ValueError("The sample must contain at least one bit.")
    if sample_size >= len(alice_key):
        raise ValueError("The sample must be smaller than the sifted key.")
    if not isinstance(seed, (int, np.integer)) or isinstance(seed, bool) \
            or seed < 0:
        raise ValueError("seed must be a non-negative integer.")
    if not isinstance(qber_limit, (int, float, np.integer, np.floating)) \
            or isinstance(qber_limit, bool) or not np.isfinite(qber_limit) \
            or not 0.0 <= qber_limit <= 0.5:
        raise ValueError("qber_limit must be between 0 and 0.5.")

    rng = np.random.default_rng(seed)
    sample = rng.choice(len(alice_key), size=sample_size, replace=False)
    keep = np.ones(len(alice_key), dtype=bool)
    keep[sample] = False

    qber = calculate_qber(alice_key[sample], bob_key[sample])
    accepted = qber <= qber_limit
    return {
        "sample_qber": qber,
        "accepted": accepted,
        "sample_indices": np.sort(sample),
        "alice_final_key": alice_key[keep] if accepted else np.array([], int),
        "bob_final_key": bob_key[keep] if accepted else np.array([], int),
    }


def xor_with_key(data, key):
    """One-time pad: XOR each message bit with one key bit.
    Doing it twice with the same key gives back the original message."""
    bits = np.unpackbits(np.frombuffer(data, dtype=np.uint8))
    if len(key) < len(bits):
        raise ValueError("The key is shorter than the message.")
    return np.packbits(bits ^ key[: len(bits)].astype(np.uint8)).tobytes()
