# Quantum concepts used in this project

Read this first. It has only what you need to understand BB84.

## 1. What is quantum computing?
Computing that stores and processes information using the rules of quantum physics. An ordinary computer uses bits. A quantum computer uses qubits.

## 2. How is it different from classical computing?

| Classical | Quantum |
|---|---|
| A bit is 0 or 1 | A qubit can be 0, 1 or a superposition of both |
| Reading a bit does not change it | Measuring a qubit can change it |
| Bits can be copied freely | An unknown qubit cannot be copied perfectly |

This project uses rows 2 and 3 for security. It does not use quantum computing for speed.

## 3. What is a qubit?
The basic unit of quantum information. In real key-sharing systems it is usually a particle of light (a photon). Here the simulator calculates its behaviour.

## 4. What is superposition?
A state that combines 0 and 1. A useful picture is a spinning coin: when it lands you see heads or tails. The picture is not perfect. A spinning coin is only unknown to us, while a qubit in superposition has no fixed 0 or 1 value yet.

The project uses two superposition states:

- `|+>` = equal mix of 0 and 1
- `|->` = equal mix of 0 and 1, but with a minus sign (opposite phase)

In the Z basis they look identical: both give 50/50. In the X basis they are perfectly different.

## 5. What is measurement?
Reading the qubit. You get 0 or 1, and the qubit "collapses" to match the answer. The old superposition is lost. **This is why Eve gets caught.**

## 6. What is a basis?
The "question" you ask the qubit. BB84 uses two:

- **Z basis:** are you |0> or |1>?
- **X basis:** are you |+> or |->?

The right question gives the right bit every time. The wrong question gives a random bit.

## 7. Which quantum gates are used?

| Gate | What it does | Where it is used |
|---|---|---|
| **X** | Flips \|0> to \|1> | Alice writes bit 1 |
| **H** (Hadamard) | Switches between the Z and X bases; makes superposition | Alice encodes, Bob and Eve choose the X basis, random bits |
| **I** (identity) | Does nothing | Marks the channel, where noise is added |
| **Measurement** | Reads the qubit | Bob, and Eve |

## 8. The no-cloning rule
An unknown quantum state cannot be copied perfectly. So Eve cannot keep a copy and pass on the original untouched. She must measure, guess the basis, and risk leaving errors.

## 9. What about entanglement?
Entanglement links two qubits so that their results are connected. **Basic BB84 does not use it**, and this project has no CNOT gate. Other key-sharing protocols, such as E91, do use entanglement. You may be asked about it in the viva, so it is explained in `viva_preparation.md`.

## 10. How does the circuit work?
Example: Alice sends bit 1 in the X basis, and Bob also chooses X.

1. The qubit starts as `|0>`.
2. **X** makes it `|1>`.
3. **H** makes it `|->`. Alice sends it.
4. Bob applies **H**, which turns `|->` back into `|1>`.
5. Bob measures and gets **1**, every time.

![Circuit](../outputs/circuit_diagrams/03_same_basis_X.png)

If Eve measures in the Z basis on the way, `|->` collapses to `|0>` or `|1>`. Bob's H then creates a new superposition, and he gets a random bit.

![Circuit with Eve](../outputs/circuit_diagrams/05_with_eve_wrong_basis.png)

## 11. Why 25% errors?
Eve picks the wrong basis half the time. When she does, Bob is wrong half the time. So 1/2 x 1/2 = 1/4 = **25%**.
