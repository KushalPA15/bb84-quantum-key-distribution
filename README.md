# BB84 Quantum Key Distribution with Qiskit

**Simulating secure key sharing and detecting an eavesdropper**

Alice wants to share a secret key with Bob. She sends it as qubits. If Eve reads the qubits on the way, quantum measurement disturbs some of them, so Alice and Bob see errors and throw the key away. This project builds that protocol (BB84) from real quantum circuits and tests it on the Qiskit Aer simulator.

- **Intern:** [Your Name]
- **Internship:** Quantum Computing Virtual Internship, [Organisation]
- **Level:** Beginner (independent project; check against the handbook)

## Main results

| Scenario | Errors in the key (QBER) | Eve's correct bits | Key accepted? |
|---|---|---|---|
| Quantum channel, no Eve | 0.0% | - | Yes |
| Quantum channel, Eve on every qubit | 25.9% (theory 25%) | 75.7% | No |
| Classical channel, Eve copies | 0.0% | 100% | Yes, wrongly |

![Error rates](outputs/charts/exp3_qber_comparison.png)

## Run it on your computer

You need Python 3.10 or newer (tested on 3.13).

```bash
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # Mac or Linux
pip install -r requirements.txt
python src/main.py             # about 1 minute; refreshes everything in outputs/
python -m pytest               # 19 tests; writes a test report
```

The last line of `main.py` should be `Done. All outputs are saved in: ...`. The seed is fixed, so with the same package versions you should get the same numbers.

## Run it in Google Colab

Open https://colab.research.google.com, choose **File → Upload notebook**, pick `notebooks/bb84_experiment.ipynb`, then **Runtime → Run all**. The notebook needs no other file.

## Folder guide

| Path | What it holds |
|---|---|
| `src/quantum_circuit.py` | Builds the quantum circuits |
| `src/simulator.py` | Runs circuits on Aer; adds channel noise |
| `src/bb84_protocol.py` | The protocol: send, sift, check, make key |
| `src/experiments.py` | The six experiments |
| `src/plots.py` | Circuit diagrams and charts |
| `src/main.py` | Runs everything and saves the outputs |
| `tests/` | 19 tests of circuits, gates, protocol and results |
| `notebooks/` | Self-contained Colab notebook, already executed |
| `outputs/` | Diagrams, charts, CSV tables, log and test report |
| `documentation/` | Quantum concepts, full project report, viva guide |
| `presentation/` | PowerPoint and speaker notes |
| `submission/` | Checklist, project summary, GitHub steps |

## Limits

This is a learning simulation, not a security product. It has no real photons, error correction, privacy amplification or authentication. It makes no claim of quantum speed-up.

## Acknowledgement

AI assistance: Claude (Anthropic) was used to help select the topic, write the code and tests, run the experiments, and draft the documentation and slides. The intern installed the project on their own Windows computer (Python 3.11) and ran the 19 automated tests, which all passed.
