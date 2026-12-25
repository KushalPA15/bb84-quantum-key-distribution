# Test report

This file is written automatically by `python -m pytest`. The actual values come from the last run.

Qiskit 2.6.3, Aer 0.18.4

| # | Test objective | Input | Expected | Actual | Status |
|---|---|---|---|---|---|
| 1 | Circuit execution: matching bases always give Alice's bit | 4 states x 200 shots | 800 of 800 | 800 of 800 | PASS |
| 2 | Measurement: wrong basis gives a random result | \|+> read in Z, 10000 shots | 50% +/- 2.5% | 50.7% zeros | PASS |
| 3 | Simulator output: quantum random bits are balanced | 10000 bits | 50% +/- 2.5% | 49.8% ones | PASS |
| 4 | Reproducibility: same seed gives same result | seed 4, twice | identical | identical | PASS |
| 5 | Algorithm: QBER calculation | 0110 vs 0100 | 0.25 | 0.25 | PASS |
| 6 | Algorithm: encrypt then decrypt | 'quantum' | 'quantum' | 'quantum' | PASS |
| 7 | Algorithm: key shorter than message is refused | 3-bit key | ValueError | ValueError | PASS |
| 8 | Algorithm: publicly compared bits leave the key | 180 sifted, 50 compared | 130 | 130 | PASS |
| 9 | Environment: Qiskit 2.x and Aer installed | package versions | qiskit 2.x | qiskit 2.6.3, aer 0.18.4 | PASS |
| 10 | Circuit creation: bit 1 in X basis, no Eve | bit=1, bases X/X | 1 X, 2 H, 1 measurement | 1 X, 2 H, 1 measurement | PASS |
| 11 | Circuit creation: Eve adds one more measurement | eve_basis=X | 2 measurements | 2 measurements | PASS |
| 12 | Gate operation: X and H prepare the 4 BB84 states | \|0>, \|1>, \|+>, \|-> | 4 of 4 correct | 4 of 4 correct | PASS |
| 13 | Gate operation: H gives an equal superposition | H on \|0> | 0.5 / 0.5 | 0.500 / 0.500 | PASS |
| 14 | Result: about half the bases match | 2000 qubits | 50% +/- 4.5% | 48.4% | PASS |
| 15 | Result: no Eve and no noise gives no errors | 2000 qubits | 0% | 0.0% | PASS |
| 16 | Result: full interception gives 25% errors | 4000 qubits | 25% +/- 4% | 25.9% | PASS |
| 17 | Result: Eve reads about 75% of the key | 4000 qubits | 75% +/- 4% | 73.2% | PASS |
| 18 | Result: 20% depolarising noise gives 10% errors | 4000 qubits | 10% +/- 3% | 10.5% | PASS |
| 19 | Result: key is rejected when Eve listens | 200-bit sample | rejected | rejected | PASS |
