# BB84 Quantum Key Distribution Security Simulator

An educational, reproducible simulation of the BB84 quantum key distribution
protocol, including intercept-and-resend attacks, noisy channels, information
reconciliation, privacy amplification, security decisions, experiments, and an
interactive Streamlit dashboard.

> [!IMPORTANT]
> This project uses **Qiskit Aer software simulation**. It does not communicate
> through a physical quantum channel or execute on real quantum hardware. The
> generated keys are demonstrations and must not be used to protect real data.

## 1. Project overview

BB84 allows Alice and Bob to establish correlated secret bits while making
interception observable through an increased quantum bit error rate (QBER).
This project models the complete educational workflow:

1. Alice generates random bits and preparation bases.
2. Qiskit circuits encode the four BB84 states.
3. Eve may perform a partial or full intercept-and-resend attack.
4. A depolarising noise model may disturb the channel.
5. Bob measures each qubit in a random basis.
6. Alice and Bob publicly compare bases and sift the key.
7. A random sample estimates QBER and decides whether to abort.
8. Simplified Cascade reconciliation corrects remaining disagreements.
9. Toeplitz universal hashing compresses the reconciled key.
10. The simulator reports whether a non-empty matching final key remains.

The original BB84 experiments are preserved. The advanced security pipeline,
dashboard, additional experiments, validation, and tests extend rather than
replace the original implementation.

## 2. Problem statement

A basic BB84 demonstration often stops after basis sifting and QBER
calculation. That is not enough to model how a usable shared key is obtained:

- noise can leave Alice and Bob with different sifted keys;
- reconciliation reveals information over the public classical channel;
- Eve may have partial information even when the measured QBER is acceptable;
- short keys may contain no defensible secret bits after leakage is deducted;
- a single attack configuration does not show how security changes with
  interception probability, noise, or transmission size.

This simulator addresses those gaps while keeping every stage visible and
understandable for teaching and internship evaluation.

## 3. BB84 theoretical background

Alice encodes each random bit in either the computational basis
(`Z`: `|0>`, `|1>`) or diagonal basis (`X`: `|+>`, `|->`). Bob independently
chooses a measurement basis. After transmission, they publicly reveal only
their bases and retain positions where the bases match.

For a full intercept-and-resend attack, Eve chooses the correct basis with
probability `1/2`. When she chooses the wrong basis, Bob receives a disturbed
state and obtains the wrong bit with probability `1/2`. The expected QBER is
therefore:

```text
1/2 x 1/2 = 1/4 = 25%
```

For interception fraction `f` and depolarising strength `p`, this project uses:

```text
expected QBER = f/4 + p/2 - f*p/4
```

The implementation aborts when the sampled QBER exceeds 11%, reflecting the
well-known asymptotic BB84 security threshold associated with idealised
security analyses. Passing this threshold alone does **not** prove that a
simulated key is unconditionally secure.

### Information reconciliation

The simplified Cascade implementation divides the key into parity blocks,
locates odd-error blocks through binary search, flips Bob's incorrect bits,
and revisits affected blocks from earlier passes. Every announced parity and
verification-hash bit is counted as information leaked over the public
classical channel.

### Privacy amplification

Alice and Bob multiply their reconciled keys by the same seeded random
Toeplitz matrix over `GF(2)`. The resulting universal hash is shorter but
reduces the usefulness of Eve's partial knowledge.

The educational output-length estimate is:

```text
floor(n * (1 - h(Q)) - leaked_bits - 2*log2(1/epsilon))
```

where `h` is binary entropy and `Q` is a conservative QBER estimate. This is
an asymptotic illustration, not a complete finite-key security proof.

## 4. System architecture

```text
User parameters / experiment configuration
                    |
                    v
        Qiskit circuit construction
          src/quantum_circuit.py
                    |
                    v
       Aer execution and noise model
             src/simulator.py
                    |
                    v
 Transmission, basis sifting and QBER sample
            src/bb84_protocol.py
                    |
          +---------+---------+
          | QBER above limit? |
          +---------+---------+
             yes /       \ no
             abort       v
                  Cascade reconciliation
                  src/error_correction.py
                            |
                            v
                   Toeplitz hashing
               src/privacy_amplification.py
                            |
                            v
                 Final acceptance decision
                     src/pipeline.py
                            |
              +-------------+-------------+
              v                           v
       Experiments/plots          Streamlit dashboard
       src/experiments.py         dashboard/app.py
       src/plots.py               dashboard/charts.py
```

### Main modules

| Module | Responsibility |
|---|---|
| `src/quantum_circuit.py` | Builds random-bit and one-qubit BB84 circuits. |
| `src/simulator.py` | Runs Qiskit Aer circuits and applies channel noise. |
| `src/bb84_protocol.py` | Transmission, basis matching, sifting, QBER sampling, and one-time-pad demonstration. |
| `src/attacks.py` | Named attack scenarios and theoretical expectations. |
| `src/error_correction.py` | Simplified Cascade reconciliation and public-leakage accounting. |
| `src/privacy_amplification.py` | Binary entropy, Toeplitz hashing, and output-length estimation. |
| `src/pipeline.py` | Coordinates a complete BB84 session and acceptance decision. |
| `src/experiments.py` | Original and advanced reproducible experiments. |
| `src/plots.py` | Matplotlib output charts and circuit diagrams. |
| `dashboard/app.py` | Interactive Streamlit user interface. |
| `dashboard/charts.py` | Reusable Altair dashboard charts. |

## 5. Implementation methodology

### Quantum transmission

Each transmitted qubit is represented by a separate Qiskit circuit. Alice
uses `X` and `H` gates to prepare the selected BB84 state. Bob applies `H`
when measuring in the X basis. Eve's optional measurement collapses the state
before she resends it.

### Channel noise

The Aer noise model attaches a depolarising error to an identity gate placed
between transmission and Bob's measurement. A depolarising strength `p`
produces an expected bit-error contribution of `p/2`.

### Parameter estimation

A seeded random sample of the sifted key is revealed and removed. The observed
QBER controls the immediate attack/noise decision. A 95% Wilson-score upper
bound is then used for Cascade sizing and privacy amplification so that a
small sample containing zero errors is not treated as proof of a perfect
channel.

### Error correction

The reconciliation stage uses six passes by default. The first pass preserves
the original order; later passes use reproducible seeded permutations. Block
sizes grow between passes but are capped at one quarter of the key so several
blocks remain available to separate hidden error pairs.

### Final verification and amplification

Alice and Bob compare a short Toeplitz verification hash after reconciliation.
If it differs, the session aborts. If it matches, both parties apply the same
Toeplitz hash for privacy amplification. A zero-length result is rejected
rather than reported as a secure key.

## 6. Implemented features

- Four-state BB84 circuit preparation and measurement.
- Alice/Bob basis reconciliation and key sifting.
- No-Eve, partial-Eve, and full intercept-and-resend scenarios.
- Arbitrary interception probabilities from 0% to 100%.
- Depolarising channel-noise simulation.
- Sampled and simulation-ground-truth QBER reporting.
- Attack detection and explicit acceptance/rejection decisions.
- Simplified Cascade reconciliation with leakage tracking.
- Toeplitz universal-hash privacy amplification.
- Seeded reproducibility for simulations, permutations, and hashes.
- Eight automated experiment groups.
- Interactive parameter controls and charts in Streamlit.
- Colab-compatible educational notebook.
- Validation for invalid dimensions, probabilities, bits, bases, seeds, and
  pipeline parameters.
- 48 automated tests covering original and advanced behaviour.

## 7. Installation

### Requirements

- Python 3.10 or newer; the verified environment used Python 3.13.1.
- Git.
- A local terminal. VS Code is optional.

```bash
git clone https://github.com/KushalPA15/bb84-quantum-key-distribution.git
cd bb84-quantum-key-distribution
python -m venv venv
```

Activate the environment:

```powershell
# Windows PowerShell
.\venv\Scripts\Activate.ps1
```

```bash
# Linux or macOS
source venv/bin/activate
```

Install dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

The verified dependency versions include Qiskit 2.6.3 and Qiskit Aer 0.18.4.

## 8. Running the simulator and experiments

### Run all eight experiments

```bash
python src/main.py
```

Generated files are written under:

```text
outputs/
├── circuit_diagrams/
├── charts/
├── measurement_results/
└── experiment_logs/
```

The machine-readable combined result is
`outputs/measurement_results/all_results.json`.

### Launch the interactive dashboard

```bash
python -m streamlit run dashboard/app.py
```

The dashboard lets users change transmission size, interception probability,
noise, QBER threshold, sample fraction, Cascade passes, security epsilon, and
random seed. It displays:

- Alice-to-Bob transmission flow and Eve's position;
- basis choices, sifting, and sampled positions;
- QBER indicators and theoretical comparison;
- reconciliation errors and revealed bits;
- privacy-amplification input/output lengths;
- final-key status and statistics;
- QBER versus interception probability;
- QBER versus channel noise;
- final-key length versus transmission size;
- key reduction through the post-processing stages.

### Run the notebook

Open `notebooks/bb84_experiment.ipynb` in Jupyter or upload it to Google
Colab, then run all cells. The notebook is self-contained and demonstrates
the protocol, reconciliation, and privacy amplification.

## 9. Verified results and visualisations

All values below come from the generated files using seed `2026`; they are not
fabricated predictions. Random simulations with other seeds will vary around
the theoretical expectations.

### Original protocol experiments

- No Eve: 2,000 qubits produced 976 sifted bits and 0% QBER.
- Full interception: 1,001 sifted bits contained 259 errors, giving 25.87%
  QBER versus the theoretical 25%.
- Eve guessed 75.7% of the full-interception sifted key correctly versus the
  theoretical 75%.
- Revealing 20 bits detected full interception in 498 of 500 trials (99.6%).
- At 40% interception, measured QBER was 10.9% versus 10% theoretically.

### Complete security-pipeline experiment

Each row used 2,000 transmitted qubits and no channel noise.

| Eve interception | True QBER | Sample QBER | Errors corrected | Public EC bits | Final key | Decision |
|---:|---:|---:|---:|---:|---:|---|
| 0% | 0.0% | 0.0% | 0 | 82 | 528 | Accepted |
| 10% | 2.6% | 2.9% | 21 | 252 | 232 | Accepted |
| 20% | 3.9% | 3.1% | 32 | 298 | 142 | Accepted |
| 30% | 8.9% | 9.3% | 72 | 544 | 0 | Rejected after amplification |
| 40% | 9.6% | 9.5% | 77 | 539 | 0 | Rejected after amplification |
| 50% | 10.4% | 9.5% | 85 | 578 | 0 | Rejected after amplification |
| 60% | 14.3% | 15.8% | Not run | Not run | 0 | QBER abort |
| 80% | 19.0% | 18.3% | Not run | Not run | 0 | QBER abort |
| 100% | 27.1% | 26.2% | Not run | Not run | 0 | QBER abort |

This demonstrates why "sample QBER below 11%" is not the only acceptance
condition: reconciliation leakage and the conservative entropy estimate can
reduce the final output to zero.

### Final key length with 4% channel noise

| Qubits sent | Sifted bits | Final key bits | Accepted |
|---:|---:|---:|:---:|
| 250 | 127 | 0 | No |
| 500 | 256 | 0 | No |
| 1,000 | 507 | 87 | Yes |
| 2,000 | 968 | 335 | Yes |
| 4,000 | 1,982 | 778 | Yes |

### Generated charts

![QBER comparison](outputs/charts/exp3_qber_comparison.png)

![Detection probability](outputs/charts/exp4_detection_probability.png)

![Partial interception](outputs/charts/exp6_partial_interception.png)

![Advanced attack scenarios](outputs/charts/exp7_attack_scenarios.png)

![Final key length](outputs/charts/exp8_final_key_length.png)

![Privacy-amplification reduction](outputs/charts/exp8_key_reduction.png)

## 10. Testing

Run the complete suite:

```bash
python -m pytest -q
```

Verified result:

```text
48 passed
```

Coverage includes:

- BB84 state preparation and matching/wrong-basis behaviour;
- basis reconciliation and key sifting;
- QBER calculation and invalid key shapes;
- public-sample removal and reproducibility;
- Cascade correction, leakage accounting, and failed verification;
- Toeplitz structure, deterministic hashing, and validation;
- privacy-amplification output length and matching keys;
- attack theory and detection decisions;
- Wilson QBER upper bounds;
- complete-pipeline reproducibility;
- invalid simulation and pipeline parameters;
- statistical agreement with expected BB84 behaviour.

The latest human-readable recorded results are written to
`outputs/experiment_logs/test_report.md`.

## 11. Security and simulation limitations

- This is a software simulation, not a real optical QKD system.
- No real quantum hardware, photons, fibre, detectors, or quantum network are
  used.
- The only implemented adversarial strategy is intercept-and-resend.
- Photon loss, detector efficiency, dark counts, source imperfections,
  side-channel attacks, and device attacks are not modelled.
- The public classical channel is not authenticated; practical QKD requires
  authentication to prevent man-in-the-middle attacks.
- The privacy-amplification formula is asymptotic and is not a composable
  finite-key proof for these short demonstrations.
- The 11% threshold is theoretical context, not an unconditional-security
  guarantee for every accepted run.
- Cascade is simplified for education and reveals idealised parity counts.
- Eve's displayed pre/post-hash agreement is a simulation metric, not a
  complete measure of accessible information.
- One Qiskit circuit is executed per qubit, which favours clarity over
  large-scale performance.
- Reproducibility is expected for the same seed and software environment, but
  statistical results can change across seeds or dependency versions.
- Generated keys must not be used for real cryptographic protection.

## 12. Future scope

- Authenticate the classical channel.
- Add a finite-key statistical analysis with explicit security parameters.
- Implement more realistic reconciliation efficiency and leakage models.
- Model photon loss, detector imperfections, dark counts, and decoy states.
- Add attacks such as photon-number splitting and detector-side-channel
  demonstrations where technically appropriate.
- Compare BB84 with protocols such as E91, B92, and decoy-state BB84.
- Optimise circuit batching for larger simulations.
- Add optional execution adapters for supported quantum backends while
  clearly separating educational simulation from physical QKD.

## 13. References and acknowledgement

### References

1. C. H. Bennett and G. Brassard, "Quantum cryptography: Public key
   distribution and coin tossing," 1984.
2. G. Brassard and L. Salvail, "Secret-key reconciliation by public
   discussion," EUROCRYPT 1993.
3. P. W. Shor and J. Preskill, "Simple Proof of Security of the BB84 Quantum
   Key Distribution Protocol," *Physical Review Letters*, 2000.
4. R. Renner, "Security of Quantum Key Distribution," PhD thesis, 2005.
5. [IBM Quantum documentation](https://quantum.cloud.ibm.com/docs/)
6. [Qiskit Aer documentation](https://qiskit.github.io/qiskit-aer/)
7. [Streamlit documentation](https://docs.streamlit.io/)

### AI-tool acknowledgement

AI tools were used as development assistants for code review, implementation
support, testing, and documentation. The earlier project documentation
acknowledged Claude (Anthropic); the advanced simulator upgrade also used
GitHub Copilot. All reported experiment values were produced by executing the
repository code, and the implementation remains subject to human review and
the limitations documented above.

---

**Project:** BB84 Quantum Key Distribution Security Simulator

**Original repository:** [KushalPA15/bb84-quantum-key-distribution](https://github.com/KushalPA15/bb84-quantum-key-distribution)

**Institution:** Alliance University
