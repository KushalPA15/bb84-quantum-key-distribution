"""
quantum_circuit.py - builds the quantum circuits used in the project.

One circuit carries ONE qubit from Alice to Bob:

    Alice prepares -> (Eve intercepts) -> channel -> Bob measures

The two "bases" (two ways to write and read a bit on a qubit):

    basis 0 = Z basis :  bit 0 -> |0>    bit 1 -> |1>
    basis 1 = X basis :  bit 0 -> |+>    bit 1 -> |->    (superpositions)
"""

import numpy as np
from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister

Z_BASIS = 0
X_BASIS = 1


def _validate_bit(name, value, allow_none=False):
    if allow_none and value is None:
        return
    if isinstance(value, bool) or not isinstance(value, (int, np.integer)) \
            or value not in (0, 1):
        expected = "0, 1, or None" if allow_none else "0 or 1"
        raise ValueError(f"{name} must be {expected}, got {value!r}.")


def build_random_bit_circuit():
    """H puts the qubit in an equal superposition, so measuring gives 0 or 1
    with 50% probability each. This is a quantum coin toss."""
    circuit = QuantumCircuit(1, 1)
    circuit.h(0)
    circuit.measure(0, 0)
    return circuit


def build_bb84_circuit(alice_bit, alice_basis, bob_basis, eve_basis=None):
    """Build the circuit for one transmitted qubit.

    alice_bit   : 0 or 1, the bit Alice wants to send
    alice_basis : Z_BASIS or X_BASIS, how Alice encodes the bit
    bob_basis   : Z_BASIS or X_BASIS, how Bob measures
    eve_basis   : None  -> nobody is listening
                  0 / 1 -> Eve measures in this basis and sends the qubit on
    """
    _validate_bit("alice_bit", alice_bit)
    _validate_bit("alice_basis", alice_basis)
    _validate_bit("bob_basis", bob_basis)
    _validate_bit("eve_basis", eve_basis, allow_none=True)

    qubit = QuantumRegister(1, "q")
    bob_result = ClassicalRegister(1, "bob")

    if eve_basis is None:
        circuit = QuantumCircuit(qubit, bob_result)
    else:
        eve_result = ClassicalRegister(1, "eve")
        circuit = QuantumCircuit(qubit, eve_result, bob_result)

    # --- Step 1: Alice prepares the qubit (it always starts as |0>) ---
    if alice_bit == 1:
        circuit.x(0)              # X gate flips |0> to |1>
    if alice_basis == X_BASIS:
        circuit.h(0)              # H gate moves it to the X basis
    circuit.barrier()

    # --- Step 2: Eve's intercept-and-resend attack (optional) ---
    if eve_basis is not None:
        if eve_basis == X_BASIS:
            circuit.h(0)          # lets Eve read in the X basis
        circuit.measure(qubit, eve_result)   # the qubit collapses here
        if eve_basis == X_BASIS:
            circuit.h(0)          # re-encode, so Bob receives a |+> or |->
        circuit.barrier()

    # --- Step 3: the channel. "id" does nothing by itself; the simulator
    #     attaches noise to this gate when we want a noisy channel. ---
    circuit.id(0)
    circuit.barrier()

    # --- Step 4: Bob measures ---
    if bob_basis == X_BASIS:
        circuit.h(0)              # lets Bob read in the X basis
    circuit.measure(qubit, bob_result)
    return circuit
