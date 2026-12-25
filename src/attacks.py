"""
attacks.py - eavesdropping scenarios and their THEORETICAL predictions.

The attack itself (intercept-and-resend) is simulated inside the quantum
circuits (quantum_circuit.py). This module only names the scenarios and
gives the textbook formulas that the simulation is compared with.

Intercept-and-resend, for one sifted bit:
  * Eve guesses the right basis half the time -> she learns the bit and Bob
    sees no error.
  * Eve guesses the wrong basis half the time -> she gets a random result,
    resends the wrong state, and Bob's bit is wrong half the time.
  So for an intercepted qubit: QBER = 1/2 * 1/2 = 1/4, and Eve's guess of
  the bit is right 1/2 + 1/2 * 1/2 = 3/4 of the time.

Channel noise (depolarising, strength p) flips a bit with probability p/2,
independently of Eve. Combining the two independent flips:
  QBER = e + p/2 - e*p,   with e = fraction / 4.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class AttackScenario:
    key: str
    label: str
    eve_fraction: float
    description: str


SCENARIOS = {
    "none": AttackScenario("none", "No eavesdropper", 0.0,
                           "Alice and Bob communicate undisturbed."),
    "partial": AttackScenario("partial", "Partial intercept-and-resend", 0.5,
                              "Eve intercepts a random half of the qubits."),
    "full": AttackScenario("full", "Full intercept-and-resend", 1.0,
                           "Eve intercepts every qubit."),
}

# Interception probabilities used for sweeps (scenario 4).
SWEEP_FRACTIONS = (0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0)


def _check_probability(name, value):
    if not 0.0 <= value <= 1.0:
        raise ValueError(f"{name} must be between 0 and 1, got {value}.")


def theoretical_qber(eve_fraction, noise_level=0.0):
    """Expected QBER for intercept-and-resend on `eve_fraction` of the
    qubits plus depolarising channel noise `noise_level`."""
    _check_probability("eve_fraction", eve_fraction)
    _check_probability("noise_level", noise_level)
    e = eve_fraction / 4
    p = noise_level / 2
    return e + p - 2 * e * p


def theoretical_eve_knowledge(eve_fraction):
    """Expected share of the sifted key Eve guesses correctly *from her
    measurements only* (unintercepted bits counted as unknown)."""
    _check_probability("eve_fraction", eve_fraction)
    return 0.75 * eve_fraction


def theoretical_eve_guess_accuracy(eve_fraction):
    """Expected share of sifted bits Eve guesses right if she fills the
    bits she did not intercept with random guesses (50% each)."""
    _check_probability("eve_fraction", eve_fraction)
    return 0.75 * eve_fraction + 0.5 * (1 - eve_fraction)


def max_undetected_fraction(qber_limit=0.11, noise_level=0.0):
    """Largest interception fraction whose EXPECTED QBER stays at or below
    the limit (in theory; random fluctuations shift it in practice)."""
    p = noise_level / 2
    if p >= qber_limit:
        return 0.0
    # Solve f/4 + p - 2*(f/4)*p = limit for f
    f = 4 * (qber_limit - p) / (1 - 2 * p)
    return max(0.0, min(1.0, f))
