# Project Report

## 1. Project title
**Secure Key Sharing with Quantum Computing: Simulating the BB84 Protocol and Detecting an Eavesdropper using Qiskit**

Intern: [Your Name] | Internship: Quantum Computing Virtual Internship, [Organisation] | Level: Beginner (independent project)

## 2. Abstract
Two people who want to communicate secretly need a shared key. On an ordinary channel the key can be copied without anyone noticing. This project simulates BB84, a protocol that sends key bits as qubits so that listening leaves errors. The protocol was built with Qiskit circuits and run on the Aer simulator, one circuit per qubit. Without an eavesdropper there were no errors in 976 kept bits. With an eavesdropper on every qubit, 25.9% of the kept bits were wrong, close to the theoretical 25%, and the key was rejected. Further experiments measured how many bits must be compared, how channel noise affects the result, and how an eavesdropper can stay hidden by listening to fewer qubits.

## 3. Introduction
Encryption needs a secret key at both ends. The hard part is delivering the key. Quantum key distribution uses the fact that measuring a qubit can disturb it. BB84 was the first such protocol, published by Bennett and Brassard in 1984 [1].

## 4. Background of quantum computing
Quantum computing stores information in qubits. A qubit can be in a superposition of 0 and 1, and measuring it gives one definite result. See `quantum_concepts.md` for simple explanations.

## 5. Problem statement
How can Alice and Bob share a secret key over a channel that Eve can listen to, and **know** whether she listened?

## 6. Objectives
1. Build the four BB84 states with quantum gates and check them.
2. Implement the full protocol: send, sift, check, make a key.
3. Simulate an intercept-and-resend attack and measure the errors it causes.
4. Find how many bits must be compared to catch Eve.
5. Study channel noise and partial listening.
6. Compare every result with theory.

## 7. Project overview
The program runs six experiments and saves circuit diagrams, charts, tables and a log. The accepted key is used to encrypt a short message, to show what the key is for.

## 8. Existing approach
Today keys are usually shared with public-key methods such as RSA or Diffie-Hellman. Their safety depends on mathematical problems that are hard for ordinary computers. A large quantum computer could solve these problems with Shor's algorithm. Also, a copied classical message shows no sign of being copied.

## 9. Proposed approach
Send the key bits as qubits in two randomly chosen bases. Compare a sample of the results. Accept the key only if the error rate is at or below 11%, the limit from the Shor-Preskill security proof [2].

## 10. Quantum concepts used
Qubit, superposition, measurement and collapse, measurement bases, and the no-cloning rule. Entanglement is **not** used.

## 11. Quantum gates and algorithm used
- **X gate:** writes bit 1.
- **H gate:** switches between the Z and X bases.
- **I gate:** marks the channel.
- **Measurement:** Bob's reading and Eve's attack.
- **Algorithm:** the BB84 protocol. It is a communication protocol, not a speed-up algorithm.

## 12. Tools and technologies

| Tool | Version tested | Use |
|---|---|---|
| Python | 3.13 | Programming language |
| Qiskit | 2.6.3 | Building and drawing circuits |
| Qiskit Aer | 0.18.4 | Quantum simulator and noise model |
| NumPy | 2.5 | Arrays and averages |
| Matplotlib | 3.11 | Charts |
| pytest | 9.2 | Tests |

## 13. System architecture

```text
INPUT                    QUANTUM PART                   CLASSICAL PART            OUTPUT
random bits and   --->   Alice prepares qubit    --->   sift: keep matching ---> key accepted
bases (H gate +          Eve may measure it             bases; compare a         or rejected,
measurement)             channel may add noise          sample; find QBER        charts, tables
                         Bob measures
simulator.py             quantum_circuit.py             bb84_protocol.py         plots.py, main.py
                         simulator.py                   experiments.py
```

## 14. Methodology
1. Generate Alice's bits and everyone's bases by measuring a qubit in superposition.
2. Build one circuit for each transmitted qubit.
3. Run each circuit **once**, because a real qubit is sent only once.
4. Keep positions where Alice's and Bob's bases match (sifting).
5. Compare bits and calculate QBER = wrong bits / compared bits.
6. Repeat for each scenario and compare with theory.

The error bars on the charts are 95% confidence intervals. All runs use a fixed seed (2026).

**One simplification:** experiments 2 to 6 use *all* kept bits to measure the QBER accurately. A real Alice and Bob would reveal only a sample. The accept/reject decision in experiments 2 and 3 does use a sample of 200 bits, and those bits are removed from the key.

## 15. Implementation details
- **Eve's attack** happens inside the same circuit: she measures in the middle, then the gates continue from the collapsed state. This matches measuring a qubit and sending on a new one in the state she saw.
- **Noise** is depolarising error attached only to the I gate. Circuits are not passed through Qiskit's optimiser, because it could remove the I gate and the noise with it.
- **Seeds** differ for each use of randomness, so Alice's, Bob's and Eve's choices are independent.
- **Result strings** look like `"1 0"` when Eve is present. Qiskit prints the last register first, so the first number is Bob's and the second is Eve's.

## 16. Source code explanation

| File | Important functions | Purpose |
|---|---|---|
| `quantum_circuit.py` | `build_bb84_circuit()` | Makes the circuit for one qubit |
| | `build_random_bit_circuit()` | Quantum coin toss |
| `simulator.py` | `run_counts()` | One circuit, many shots |
| | `run_single_shots()` | Many circuits, one shot each |
| | `make_noise_model()` | Channel noise |
| `bb84_protocol.py` | `send_qubits()` | Whole transmission |
| | `calculate_qber()` | Error rate |
| | `check_and_make_key()` | Accept or reject; remove revealed bits |
| | `xor_with_key()` | Encrypt or decrypt a message |
| `experiments.py` | `experiment_1_...` to `experiment_6_...` | The six experiments |
| `plots.py` | `draw_circuits()`, `plot_...()` | Images |
| `main.py` | `main()` | Runs and saves everything |

## 17. Quantum circuit explanation
Alice sends bit 1 in the X basis; Bob reads in the X basis:

![Same basis](../outputs/circuit_diagrams/03_same_basis_X.png)

X makes |1>, H makes |->, I is the channel, Bob's H returns the qubit to |1>, and the measurement gives 1. The grey dashed lines (barriers) only separate the stages.

The same case with Eve measuring in the wrong basis:

![Eve in the wrong basis](../outputs/circuit_diagrams/05_with_eve_wrong_basis.png)

Her measurement destroys |->. Bob now gets 0 or 1 with equal chance. All six diagrams are in `outputs/circuit_diagrams`.

## 18. Simulation and execution
Run `python src/main.py`. It took about one minute on the test machine. Experiment 4 is the largest part, with about 69,000 single-qubit circuits.

## 19. Results and outputs

### Experiment 1: matching and different bases (1024 shots each)

| State sent | Bob's basis | Bases match? | Count of 0 | Count of 1 |
|---|---|---|---|---|
| \|0> | Z | yes | 1024 | 0 |
| \|0> | X | no | 500 | 524 |
| \|1> | Z | yes | 0 | 1024 |
| \|1> | X | no | 538 | 486 |
| \|+> | Z | no | 517 | 507 |
| \|+> | X | yes | 1024 | 0 |
| \|-> | Z | no | 524 | 500 |
| \|-> | X | yes | 0 | 1024 |

![Histograms](../outputs/charts/exp1_measurement_histograms.png)

Matching bases always gave Alice's bit. Different bases gave roughly 50/50. This shows superposition and measurement.

### Experiments 2 and 3: with and without Eve (2000 qubits each)

| | No Eve | Eve on every qubit |
|---|---|---|
| Kept after sifting | 976 (48.8%) | 1001 |
| Wrong bits | 0 | 259 |
| QBER | 0.0% | 25.9% ± 2.7% |
| QBER in 200-bit sample | 0.0% | 23.0% |
| Key accepted? | Yes, 776 bits left | No |

Eve read 75.7% of the kept bits correctly (theory 75%). The message "Meet at 5 pm" was encrypted to `a88f15b84554bbb74c19d9fe` and decrypted correctly with Bob's key.

**Classical comparison:** on an ordinary channel Eve can copy every bit, giving 100% knowledge and 0% errors. This follows from how classical bits work; the code only illustrates it.

![QBER comparison](../outputs/charts/exp3_qber_comparison.png)

### Experiment 4: how many bits catch Eve? (500 trials each)

| Bits compared | Caught | Measured | Theory 1 - (3/4)^k |
|---|---|---|---|
| 1 | 120 / 500 | 24.0% | 25.0% |
| 2 | 234 / 500 | 46.8% | 43.8% |
| 4 | 347 / 500 | 69.4% | 68.4% |
| 6 | 429 / 500 | 85.8% | 82.2% |
| 8 | 446 / 500 | 89.2% | 90.0% |
| 10 | 474 / 500 | 94.8% | 94.4% |
| 15 | 498 / 500 | 99.6% | 98.7% |
| 20 | 498 / 500 | 99.6% | 99.7% |

![Detection](../outputs/charts/exp4_detection_probability.png)

This assumes a perfect channel, where one error is enough to prove that something is wrong.

### Experiment 5: noise

| Noise level | QBER, no Eve | Theory | QBER, with Eve | Theory |
|---|---|---|---|---|
| 0% | 0.0% | 0.0% | 25.1% | 25.0% |
| 5% | 2.8% | 2.5% | 25.9% | 26.2% |
| 10% | 4.6% | 5.0% | 29.4% | 27.5% |
| 15% | 8.6% | 7.5% | 28.7% | 28.7% |
| 20% | 10.6% | 10.0% | 31.4% | 30.0% |
| 25% | 12.1% | 12.5% | 32.5% | 31.2% |
| 30% | 13.8% | 15.0% | 32.4% | 32.5% |

![Noise](../outputs/charts/exp5_noise_vs_eve.png)

Noise alone causes errors. At 20% noise the QBER was 10.6%, just under the limit; at 25% noise it was 12.1%, so an honest key would be rejected.

### Experiment 6: Eve listens to only some qubits

| Qubits intercepted | QBER | Theory | Key bits Eve read correctly |
|---|---|---|---|
| 0% | 0.0% | 0.0% | 0.0% |
| 20% | 4.2% | 5.0% | 13.0% |
| 40% | 10.9% | 10.0% | 29.4% |
| 60% | 14.4% | 15.0% | 44.3% |
| 80% | 20.8% | 20.0% | 57.7% |
| 100% | 24.6% | 25.0% | 73.1% |

![Partial interception](../outputs/charts/exp6_partial_interception.png)

At 40% interception the QBER was 10.9%, still under 11%, yet Eve had read 29.4% of the key correctly. She does not know which of her bits are correct until the bases are announced. This is why real systems shorten the key afterwards (privacy amplification).

### Tests
All 19 tests passed. See `outputs/experiment_logs/test_report.md` for each objective, input, expected value, actual value and status.

## 20. Observations and learnings
- The same qubit gives a certain or a random answer depending on the basis.
- Roughly half the qubits are lost in sifting. This is the price of random bases.
- Results were close to theory but not exact, because measurement is random and the samples are limited.
- An error does not say *who* caused it. Noise and Eve look alike.

## 21. Challenges faced
1. Showing Eve's measure-and-resend step correctly.
2. Adding noise to the channel only, not to Alice's or Bob's gates.
3. Keeping random choices independent but repeatable.
4. Telling noise apart from Eve.

## 22. Solutions implemented
1. A mid-circuit measurement with its own classical register.
2. An I gate that marks the channel and carries the noise.
3. A different fixed seed for each random choice.
4. The 11% limit: reject the key whatever the cause.

## 23. Limitations
- It is a simulation. The simulator's randomness comes from a computer algorithm, so these keys must not be used for real secrets.
- Only the intercept-and-resend attack is tested. Stronger attacks exist.
- There is no error correction, privacy amplification or authentication. Without authentication Eve could pretend to be Bob.
- Photon loss and detector faults are not modelled.
- A 200-bit sample only estimates the error rate, so a borderline case can be judged wrongly.

## 24. Conclusion
The project built BB84 from quantum circuits and showed its main idea with measured data: listening leaves errors. Full interception gave 25.9% errors against a theoretical 25%, and comparing 20 bits caught Eve in 99.6% of trials. The project also showed the limits: noise looks like Eve, and a careful Eve can stay under the threshold.

## 25. Future scope
- Add error correction and privacy amplification.
- Run a few circuits on real IBM quantum hardware.
- Compare with the entanglement-based E91 protocol.
- Model photon loss over distance.

## 26. References
1. C. H. Bennett and G. Brassard, "Quantum cryptography: Public key distribution and coin tossing", *Proc. IEEE Int. Conf. on Computers, Systems and Signal Processing*, Bangalore, India, 1984. Reprinted in *Theoretical Computer Science* 560 (2014) 7-11. Scan: https://arxiv.org/abs/2003.06557
2. P. W. Shor and J. Preskill, "Simple Proof of Security of the BB84 Quantum Key Distribution Protocol", *Physical Review Letters* 85 (2000) 441. https://arxiv.org/abs/quant-ph/0003004 (source of the 11% limit)
3. A. Javadi-Abhari et al., "Quantum computing with Qiskit", 2024. https://arxiv.org/abs/2405.08810
4. IBM Quantum documentation, "Build noise models". https://quantum.cloud.ibm.com/docs/guides/build-noise-models
5. Qiskit Aer documentation. https://qiskit.github.io/qiskit-aer/

### Acknowledgement
AI assistance: Claude (Anthropic) was used to help select the topic, write the code and tests, run the experiments, and draft the documentation and slides. The intern installed the project on their own Windows computer (Python 3.11) and ran the 19 automated tests, which all passed.
