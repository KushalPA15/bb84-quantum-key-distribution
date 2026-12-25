"""
simulator.py - runs circuits on the Qiskit Aer quantum simulator.

A simulator is an ordinary computer program that calculates how qubits would
behave. The seed makes the "random" results repeat, so anyone can check them.
"""

import numpy as np
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, depolarizing_error

from quantum_circuit import build_random_bit_circuit


def make_noise_model(noise_level):
    """Depolarising noise on the channel ("id") gate only.

    With probability `noise_level` the qubit's state is completely scrambled.
    A scrambled qubit gives the wrong bit half the time, so the expected
    error rate from noise alone is noise_level / 2.
    """
    model = NoiseModel()
    if noise_level > 0:
        model.add_all_qubit_quantum_error(
            depolarizing_error(noise_level, 1), ["id"]
        )
    return model


def make_simulator(seed, noise_level=0.0):
    """Create a simulator with a fixed seed and an optional noisy channel."""
    if noise_level > 0:
        return AerSimulator(seed_simulator=seed,
                            noise_model=make_noise_model(noise_level))
    return AerSimulator(seed_simulator=seed)


def run_counts(circuit, shots, seed):
    """Run ONE circuit many times and return the counts, e.g. {'0': 510, '1': 514}."""
    return make_simulator(seed).run(circuit, shots=shots).result().get_counts()


def run_single_shots(circuits, seed, noise_level=0.0):
    """Run MANY circuits once each, as in real BB84 where each qubit is sent once.

    Returns a list of strings: "bob", or "bob eve" when Eve is in the circuit.
    """
    result = make_simulator(seed, noise_level).run(circuits, shots=1).result()
    return [next(iter(result.get_counts(i))) for i in range(len(circuits))]


def quantum_random_bits(n, seed):
    """Get n random bits by measuring a qubit in superposition n times."""
    result = make_simulator(seed).run(
        build_random_bit_circuit(), shots=n, memory=True
    ).result()
    return np.array([int(b) for b in result.get_memory()])
