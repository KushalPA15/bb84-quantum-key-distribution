"""Tests for the environment, the circuits and the gates."""

from importlib.metadata import version

import numpy as np
from qiskit.quantum_info import Statevector

from quantum_circuit import build_bb84_circuit, build_random_bit_circuit


def test_environment(record):
    q, a = version("qiskit"), version("qiskit-aer")
    record("Environment: Qiskit 2.x and Aer installed", "package versions",
           "qiskit 2.x", f"qiskit {q}, aer {a}", q.startswith("2."))


def test_simple_circuit_gates(record):
    ops = dict(build_bb84_circuit(1, 1, 1).count_ops())
    record("Circuit creation: bit 1 in X basis, no Eve", "bit=1, bases X/X",
           "1 X, 2 H, 1 measurement",
           f"{ops['x']} X, {ops['h']} H, {ops['measure']} measurement",
           ops["x"] == 1 and ops["h"] == 2 and ops["measure"] == 1)


def test_eve_adds_a_measurement(record):
    n = build_bb84_circuit(0, 0, 0, eve_basis=1).count_ops()["measure"]
    record("Circuit creation: Eve adds one more measurement", "eve_basis=X",
           "2 measurements", f"{n} measurements", n == 2)


def test_gates_make_the_right_states(record):
    """Compare Alice's prepared state with the textbook state vector."""
    r = 1 / np.sqrt(2)
    textbook = {(0, 0): [1, 0], (1, 0): [0, 1], (0, 1): [r, r], (1, 1): [r, -r]}
    good = 0
    for (bit, basis), vector in textbook.items():
        # Bob in Z adds no gate, so removing the measurement leaves Alice's state
        qc = build_bb84_circuit(bit, basis, 0)
        qc.remove_final_measurements()
        good += np.allclose(Statevector(qc).data, vector)
    record("Gate operation: X and H prepare the 4 BB84 states",
           "|0>, |1>, |+>, |->", "4 of 4 correct", f"{good} of 4 correct",
           good == 4)


def test_random_bit_circuit_is_fair(record):
    qc = build_random_bit_circuit()
    qc.remove_final_measurements()
    p = Statevector(qc).probabilities()
    record("Gate operation: H gives an equal superposition", "H on |0>",
           "0.5 / 0.5", f"{p[0]:.3f} / {p[1]:.3f}", np.allclose(p, 0.5))
