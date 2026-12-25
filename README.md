# Quantum Key Distribution with Qiskit

### Simulating Secure Key Sharing and Detecting an Eavesdropper Using the BB84 Protocol

## Overview

Quantum Key Distribution (QKD) enables two parties to establish a shared secret key using the principles of quantum mechanics.

This project implements the BB84 Quantum Key Distribution protocol using Python and Qiskit. It simulates communication between Alice and Bob while introducing Eve, an eavesdropper, who attempts to intercept transmitted qubits.

Since measuring a quantum state can disturb it, Eve's interference introduces errors that Alice and Bob can detect using the Quantum Bit Error Rate (QBER).

The project uses Qiskit Aer to simulate quantum circuits and evaluate the BB84 protocol under different conditions.

---

## Project Information

- **Intern:** Kushal P
- **Internship:** Quantum Computing Virtual Internship – 1BMB
- **Institution:** Alliance University
- **Project Level:** Beginner – Independent Project

## Key Results

| Scenario                               | QBER  | Eve's correct bits | Key status |
| -------------------------------------- | ----- | ------------------ | ---------- |
| Quantum channel without Eve            | 0.0%  | —                  | Accepted   |
| Quantum channel with full interception | 25.9% | 75.7%              | Rejected   |

The simulated error rate of 25.9% closely matches the theoretical value of 25%.

**Classical channel comparison:** An ordinary classical bit can be copied without introducing errors. This is an illustrative comparison rather than a separately simulated experiment.

## Results Visualization

[View QBER Comparison Chart](outputs/charts/exp3_qber_comparison.png)

## Experiments Performed

The project includes six experiments:

### Experiment 1: BB84 State Verification

Tests the four BB84 states and verifies the measurement outcomes under matching and different bases.

### Experiment 2: Communication Without Eve

Simulates communication between Alice and Bob without an eavesdropper and verifies that matching-basis measurements produce no errors.

### Experiment 3: Intercept-and-Resend Attack

Introduces Eve into the communication channel and measures the errors caused by her measurements.

### Experiment 4: Eavesdropper Detection

Studies how the number of compared bits affects the probability of detecting Eve.

### Experiment 5: Quantum Channel Noise

Analyses how different levels of depolarising noise affect the QBER.

### Experiment 6: Partial Interception

Studies how Eve's interception percentage affects the error rate and the information she obtains.

---

## Main Results

| Scenario                                |  QBER | Eve's Correct Bits | Key Status |
| --------------------------------------- | ----: | -----------------: | ---------- |
| Quantum channel without Eve             |  0.0% |                  — | Accepted   |
| Quantum channel with Eve on every qubit | 25.9% |              75.7% | Rejected   |

The theoretical QBER under a full intercept-and-resend attack is 25%. The simulation produced 25.9%, which is close to the theoretical expectation.

Additional observations:

- Without Eve, 976 bits were retained after basis sifting with zero errors.
- With Eve intercepting every qubit, 259 out of 1001 retained bits were incorrect.
- Comparing 20 bits detected Eve in 99.6% of 500 trials.
- At 40% interception, the measured QBER was 10.9%, just below the 11% threshold.

### QBER Comparison

![QBER Comparison](outputs/charts/exp3_qber_comparison.png)

### Eavesdropper Detection Probability

![Eavesdropper Detection](outputs/charts/exp4_detection_probability.png)

### Partial Interception Results

![Partial Interception](outputs/charts/exp6_partial_interception.png)

**Classical Channel Comparison:** On a classical channel, an eavesdropper can copy ordinary bits without introducing errors. This is an illustrative comparison, not a separately implemented simulation.

---

## Testing and Validation

The project includes automated tests using pytest.

**Test Results: 19 tests passed.**

Testing covers:

- Quantum circuit construction.
- Quantum gate operations.
- BB84 protocol functionality.
- Measurement and basis verification.
- Eavesdropper detection.
- Simulation results and expected behaviour.

The simulation uses fixed random seeds to make experimental runs reproducible under the same software environment.

---

## Installation and Execution

### Prerequisites

- Python 3.10 or newer.
- Git.
- VS Code (optional).

### 1. Clone the Repository

```bash
git clone https://github.com/KushalPA15/bb84-quantum-key-distribution.git

cd bb84-quantum-key-distribution
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

### 3. Activate the Environment

**Windows:**

```bash
venv\Scripts\activate
```

**Linux / macOS:**

```bash
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the Project

```bash
python src/main.py
```

The program executes all six experiments and generates the corresponding outputs, including quantum circuit diagrams, charts, tables and experiment logs.

### 6. Run Automated Tests

```bash
python -m pytest
```

---

## Run Using Google Colab

The project also provides a self-contained Jupyter notebook.

1. Open [Google Colab](https://colab.research.google.com/).
2. Select **File → Upload notebook**.
3. Upload `notebooks/bb84_experiment.ipynb`.
4. Select **Runtime → Run all**.

The notebook contains the experiment implementation and can be executed without manually installing the project locally.

---

## Project Structure

```text
bb84-quantum-key-distribution/
│
├── src/
│   ├── quantum_circuit.py
│   ├── simulator.py
│   ├── bb84_protocol.py
│   ├── experiments.py
│   ├── plots.py
│   └── main.py
│
├── tests/
│
├── notebooks/
│   └── bb84_experiment.ipynb
│
├── outputs/
│   ├── circuit_diagrams/
│   ├── charts/
│   ├── tables/
│   └── experiment_logs/
│
├── documentation/
│
├── presentation/
│
├── submission/
│
├── requirements.txt
└── README.md
```

### Directory Description

- **src/** – Contains the implementation of quantum circuits, simulator, BB84 protocol and experiments.
- **tests/** – Contains automated tests for circuits, gates and protocol functionality.
- **notebooks/** – Contains the Google Colab notebook.
- **outputs/** – Stores generated charts, circuit diagrams, CSV tables and experiment logs.
- **documentation/** – Contains the project report and supporting documentation.
- **presentation/** – Contains the project presentation and speaker notes.
- **submission/** – Contains project submission materials.

---

## Limitations

- This is a quantum computing simulation, not a real quantum communication system.
- No physical photons or real quantum hardware are used.
- Only the intercept-and-resend attack is implemented.
- Error correction and privacy amplification are not implemented.
- Authentication between Alice and Bob is not implemented.
- Photon loss and detector faults are not modelled.
- The generated keys must not be used for real-world security.

---

## Future Scope

- Implement quantum error correction.
- Add privacy amplification to improve key security.
- Execute quantum circuits on real IBM quantum hardware.
- Model photon loss over communication distance.
- Compare BB84 with the entanglement-based E91 protocol.
- Explore additional eavesdropping attack strategies.

---

## Documentation

Additional project materials:

- **Project Report:** Add your project report link here.
- **Project Presentation:** Add your PowerPoint link here.
- **Source Code:** [GitHub Repository](https://github.com/KushalPA15/bb84-quantum-key-distribution)

---

## Acknowledgement

AI assistance: Claude (Anthropic) was used to assist with project topic selection, code development, testing, experiments, and preparation of project documentation and presentation.

The project was installed and executed on a local Windows computer, and all 19 automated tests passed.

External research papers and Qiskit documentation used during development are acknowledged in the project report.

---

## References

1. Bennett, C. H. and Brassard, G. (1984). Quantum cryptography: Public key distribution and coin tossing.
2. Shor, P. W. and Preskill, J. (2000). Simple Proof of Security of the BB84 Quantum Key Distribution Protocol.
3. [Quantum Computing with Qiskit](https://arxiv.org/abs/2405.08810).
4. [IBM Quantum Documentation – Noise Models](https://quantum.cloud.ibm.com/docs/guides/build-noise-models).
5. [Qiskit Aer Documentation](https://qiskit.github.io/qiskit-aer/).

---

**Project:** Quantum Key Distribution with Qiskit  
**Protocol:** BB84  
**Institution:** Alliance University
