# Quantum Key Distribution with Qiskit

**Simulating Secure Key Sharing and Detecting an Eavesdropper Using the BB84 Protocol**

## Overview

Quantum Key Distribution (QKD) allows two parties to establish a shared secret key using the principles of quantum mechanics.

This project implements the BB84 Quantum Key Distribution protocol using Python and Qiskit. It simulates communication between Alice and Bob while introducing Eve, an eavesdropper, who attempts to intercept transmitted qubits.

Since measuring a quantum state can disturb it, Eve's interference introduces errors that Alice and Bob can detect by calculating the Quantum Bit Error Rate (QBER).

The project uses Qiskit Aer to simulate quantum circuits and evaluate the security of the BB84 protocol under different conditions.

## Project Details

- **Intern:** Kushal
- **Internship:** Quantum Computing Virtual Internship, 1BMB
- **Institution:** Alliance University
- **Project Level:** Beginner – Independent Project

## Key Results

| Scenario | QBER | Eve's correct bits | Key status |
|---|---|---|---|
| Quantum channel without Eve | 0.0% | — | Accepted |
| Quantum channel with full interception | 25.9% | 75.7% | Rejected |

The simulated error rate of 25.9% closely matches the theoretical value of 25%.

**Classical channel comparison:** An ordinary classical bit can be copied without introducing errors. This is an illustrative comparison rather than a separately simulated experiment.

## Results Visualization

[View QBER Comparison Chart](outputs/charts/exp3_qber_comparison.png)

## Experiments Performed

The project includes six experiments:

1. **BB84 State Verification:** Testing quantum states and measurement bases.
2. **Communication Without Eve:** Verifying secure transmission without interception.
3. **Intercept-and-Resend Attack:** Measuring errors introduced by Eve.
4. **Eavesdropper Detection:** Studying how the number of compared bits affects detection probability.
5. **Quantum Channel Noise:** Analysing the effect of different noise levels.
6. **Partial Interception:** Studying how Eve's interception percentage affects QBER.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.13 | Main programming language |
| Qiskit 2.6.3 | Quantum circuit construction |
| Qiskit Aer 0.18.4 | Quantum circuit simulation |
| NumPy | Numerical calculations |
| Matplotlib | Data visualization |
| pytest | Automated testing |

## Installation and Execution

### Prerequisites

- Python 3.10 or newer
- Git
- VS Code (optional)

### 1. Clone the repository

```bash
git clone https://github.com/KushalPA15/bb84-quantum-key-distribution.git
cd bb84-quantum-key-distribution
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

**Windows:**

```bat
venv\Scripts\activate
```

**Mac/Linux:**

```bash
source venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the project

```bash
python src/main.py
```

The program executes all six experiments and generates the corresponding outputs, including circuit diagrams, charts, tables and experiment logs.

### 6. Run automated tests

```bash
python -m pytest
```

**Test Results:** 19 automated tests passed.

## Run Using Google Colab

The project also provides a self-contained Jupyter notebook.

1. Open [Google Colab](https://colab.research.google.com/).
2. Select **File → Upload notebook**.
3. Upload `notebooks/bb84_experiment.ipynb`.
4. Select **Runtime → Run all**.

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
├── presentation/
├── submission/
├── requirements.txt
└── README.md
```

## Important Directories

- `src/` – Implementation of quantum circuits, BB84 protocol and experiments.
- `tests/` – Automated tests for circuits, gates and protocol functionality.
- `notebooks/` – Google Colab implementation.
- `outputs/` – Generated charts, circuit diagrams, tables and experiment results.
- `documentation/` – Project report and supporting documentation.
- `presentation/` – Project presentation and speaker notes.
- `submission/` – Project submission materials.

## Limitations

- This is a quantum computing simulation, not a real quantum communication system.
- No physical photons or real quantum hardware are used.
- Only the intercept-and-resend attack is implemented.
- Error correction and privacy amplification are not implemented.
- Authentication between Alice and Bob is not implemented.
- Photon loss and detector faults are not modelled.
- The generated keys must not be used for real-world security.

## Future Improvements

- Implement quantum error correction.
- Add privacy amplification.
- Test circuits on real IBM quantum hardware.
- Model photon loss over communication distance.
- Compare BB84 with the entanglement-based E91 protocol.

## Acknowledgement

AI assistance: Claude (Anthropic) was used to help select the project topic, develop the code and tests, conduct experiments, and prepare the project documentation and presentation.

The project was installed and executed on a local Windows computer, and all 19 automated tests passed.

---

**Project:** Quantum Key Distribution with Qiskit  
**Protocol:** BB84  
**Institution:** Alliance University
