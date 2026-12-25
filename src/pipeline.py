"""
pipeline.py - one complete BB84 session from qubits to a final key.

    1. Quantum transmission   (bb84_protocol.send_qubits, Qiskit Aer)
    2. Basis sifting          (keep positions where the bases match)
    3. Parameter estimation   (publicly compare a random sample -> QBER)
    4. Attack detection       (abort if the sample QBER is above the limit)
    5. Error correction       (error_correction.cascade_reconcile)
    6. Privacy amplification  (privacy_amplification.amplify_privacy)

Each stage's output is kept in a QKDResult so it can be printed, tested,
or shown in the dashboard. Simulation-only "ground truth" values (such as
the true number of errors) are clearly named; real Alice and Bob cannot
see them.
"""

from dataclasses import dataclass, field

import numpy as np

from attacks import theoretical_qber
from bb84_protocol import (
    QBER_LIMIT, Transmission, calculate_qber, check_and_make_key,
    send_qubits, validate_inputs,
)
from error_correction import ReconciliationResult, cascade_reconcile
from privacy_amplification import AmplificationResult, amplify_privacy


@dataclass
class QKDParameters:
    """All user-adjustable settings of one session."""
    n_qubits: int = 2000
    eve_fraction: float = 0.0
    noise_level: float = 0.0
    sample_fraction: float = 0.2     # share of the sifted key revealed
    qber_threshold: float = QBER_LIMIT
    cascade_passes: int = 6
    epsilon: float = 1e-10           # privacy-amplification failure target
    seed: int = 2026

    def validate(self):
        validate_inputs(self.n_qubits, self.seed, self.eve_fraction,
                        self.noise_level)
        if self.n_qubits < 20:
            raise ValueError("Use at least 20 qubits so that sifting leaves "
                             "bits for both the sample and the key.")
        if not 0.0 < self.sample_fraction < 1.0:
            raise ValueError("sample_fraction must be between 0 and 1 "
                             "(exclusive).")
        if not 0.0 <= self.qber_threshold <= 0.5:
            raise ValueError("qber_threshold must be between 0 and 0.5.")
        if not isinstance(self.cascade_passes, (int, np.integer)) \
                or isinstance(self.cascade_passes, bool) \
                or not 1 <= self.cascade_passes <= 10:
            raise ValueError("cascade_passes must be an integer from 1 to 10.")
        if not 0.0 < self.epsilon < 1.0:
            raise ValueError("epsilon must be between 0 and 1.")


@dataclass
class QKDResult:
    params: QKDParameters
    transmission: Transmission
    sample_indices: np.ndarray
    sample_qber: float
    detected: bool                    # sample QBER above the threshold?
    alice_remaining: np.ndarray       # sifted key minus the public sample
    bob_remaining: np.ndarray
    reconciliation: ReconciliationResult | None = None
    amplification: AmplificationResult | None = None
    accepted: bool = False
    status: str = ""
    stage_lengths: dict = field(default_factory=dict)
    pa_qber: float | None = None      # QBER estimate used for the key length

    # ---- simulation ground truth ----
    @property
    def sifted_length(self):
        return len(self.transmission.alice_key)

    @property
    def sifted_errors(self):
        t = self.transmission
        return int(np.sum(t.alice_key != t.bob_key))

    @property
    def true_qber(self):
        t = self.transmission
        return calculate_qber(t.alice_key, t.bob_key)

    @property
    def theory_qber(self):
        return theoretical_qber(self.params.eve_fraction,
                                self.params.noise_level)

    @property
    def final_key_length(self):
        return self.amplification.output_length \
            if self.accepted and self.amplification else 0

    @property
    def final_alice_key(self):
        if self.accepted and self.amplification:
            return self.amplification.alice_key
        return np.array([], dtype=int)

    @property
    def final_bob_key(self):
        if self.accepted and self.amplification:
            return self.amplification.bob_key
        return np.array([], dtype=int)

    def summary(self):
        """Flat dictionary of the key numbers (for CSV, JSON and tables)."""
        p, rec, amp = self.params, self.reconciliation, self.amplification
        return {
            "qubits_sent": p.n_qubits,
            "eve_fraction": p.eve_fraction,
            "noise_level": p.noise_level,
            "sifted_bits": self.sifted_length,
            "sifted_errors": self.sifted_errors,
            "true_qber": self.true_qber,
            "theory_qber": self.theory_qber,
            "sample_bits": len(self.sample_indices),
            "sample_qber": self.sample_qber,
            "attack_detected": self.detected,
            "bits_after_sample": len(self.alice_remaining),
            "errors_before_ec": rec.errors_before if rec else None,
            "errors_after_ec": rec.errors_after if rec else None,
            "ec_bits_revealed": rec.bits_revealed if rec else None,
            "ec_verified": rec.verified if rec else None,
            "pa_input_bits": amp.input_length if amp else None,
            "pa_qber_estimate": self.pa_qber,
            "final_key_bits": self.final_key_length,
            "eve_agreement_before_pa": amp.eve_agreement_before if amp else None,
            "eve_agreement_after_pa": amp.eve_agreement_after if amp else None,
            "keys_identical": bool(np.array_equal(self.final_alice_key,
                                                  self.final_bob_key))
            if self.accepted else None,
            "accepted": self.accepted,
            "status": self.status,
        }


def qber_upper_bound(observed_qber, sample_size, z_score=1.96):
    """Wilson-score upper confidence bound for a sampled QBER.

    The observed sample rate can underestimate the channel error rate,
    especially when the sample is short or contains no errors. This bound is
    used as a conservative engineering estimate for Cascade block sizing and
    privacy amplification. It is not a finite-key security proof.
    """
    if not isinstance(sample_size, (int, np.integer)) or isinstance(
            sample_size, bool) or sample_size < 1:
        raise ValueError("sample_size must be a positive integer.")
    if not isinstance(observed_qber, (int, float, np.integer, np.floating)) \
            or isinstance(observed_qber, bool) \
            or not np.isfinite(observed_qber) \
            or not 0.0 <= observed_qber <= 0.5:
        raise ValueError("observed_qber must be a finite number from 0 to 0.5.")
    if not isinstance(z_score, (int, float, np.integer, np.floating)) \
            or isinstance(z_score, bool) or not np.isfinite(z_score) \
            or z_score <= 0:
        raise ValueError("z_score must be a positive finite number.")

    n = float(sample_size)
    z2 = float(z_score) ** 2
    denominator = 1 + z2 / n
    centre = (float(observed_qber) + z2 / (2 * n)) / denominator
    margin = float(z_score) * np.sqrt(
        float(observed_qber) * (1 - float(observed_qber)) / n
        + z2 / (4 * n * n)
    ) / denominator
    return min(0.5, float(centre + margin))


def _eve_guess(transmission, keep_mask, seed):
    """Eve's best guess of the remaining sifted key (simulation only):
    her measured bit where she intercepted, a coin toss elsewhere."""
    eve = transmission.eve_key[keep_mask].copy()
    unknown = eve < 0
    eve[unknown] = np.random.default_rng(seed).integers(0, 2, unknown.sum())
    return eve


def run_qkd_session(params=None, transmission=None):
    """Run every BB84 stage and return a QKDResult.

    transmission : optionally reuse an already simulated Transmission (it
                   must match params.n_qubits); otherwise one is simulated.
    """
    params = params or QKDParameters()
    params.validate()
    seed = params.seed

    t = transmission or send_qubits(params.n_qubits, seed,
                                    params.eve_fraction, params.noise_level)
    if len(t.alice_bits) != params.n_qubits:
        raise ValueError("Transmission size does not match n_qubits.")
    sifted = len(t.alice_key)
    stages = {"Transmitted qubits": params.n_qubits, "Sifted key": sifted}

    sample_size = int(round(sifted * params.sample_fraction))
    sample_size = min(max(1, sample_size), sifted - 2)
    if sample_size < 1:
        raise ValueError("Too few sifted bits to estimate the QBER.")
    check = check_and_make_key(t, sample_size, seed, params.qber_threshold)
    keep = np.ones(sifted, dtype=bool)
    keep[check["sample_indices"]] = False
    alice_rest, bob_rest = t.alice_key[keep], t.bob_key[keep]
    stages["After QBER sample"] = len(alice_rest)

    result = QKDResult(params, t, check["sample_indices"],
                       check["sample_qber"], not check["accepted"],
                       alice_rest, bob_rest, stage_lengths=stages)

    if result.detected:
        result.status = (f"Aborted: sample QBER {result.sample_qber:.1%} is "
                         f"above the {params.qber_threshold:.0%} limit "
                         "- possible eavesdropping (or a very noisy channel).")
        return result

    # The sample QBER is only an estimate; blocks that are too large let
    # pairs of errors hide. Use a Wilson upper bound, which remains useful
    # even when the public sample contains zero errors.
    m = len(result.sample_indices)
    q_upper = qber_upper_bound(result.sample_qber, m)
    rec = cascade_reconcile(alice_rest, bob_rest, q_upper,
                            seed + 7, passes=params.cascade_passes)
    result.reconciliation = rec
    stages["After error correction"] = len(rec.bob_key_after)
    if not rec.verified:
        result.status = ("Aborted: error correction could not make the keys "
                         "identical (verification hash differs).")
        return result

    # Privacy amplification must not rely on simulation ground truth or on
    # the number of flips Cascade happened to make. Reuse the public sample's
    # conservative upper bound.
    pa_qber = q_upper
    result.pa_qber = pa_qber
    amp = amplify_privacy(rec.alice_key, rec.bob_key_after,
                          pa_qber, rec.bits_revealed, seed + 8,
                          params.epsilon,
                          eve_guess=_eve_guess(t, keep, seed + 9))
    result.amplification = amp
    stages["Final key"] = amp.output_length
    if amp.output_length == 0:
        result.status = ("Aborted: after subtracting Eve's possible "
                         "information and the revealed parities, no secret "
                         "bits remain. Send more qubits.")
        return result

    result.accepted = True
    result.status = (f"Accepted: {amp.output_length}-bit final key "
                     "shared by Alice and Bob.")
    return result
