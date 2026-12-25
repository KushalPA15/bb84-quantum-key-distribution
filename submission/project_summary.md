# Project summary

**Title:** Secure Key Sharing with Quantum Computing: Simulating the BB84 Protocol and Detecting an Eavesdropper using Qiskit

**Intern:** [Your Name]
**Level:** Beginner (independent project)
**Links:** GitHub: [add link] | Colab: [add link]

The project simulates BB84 quantum key distribution. Alice sends random key bits as qubits in two random bases, and Bob measures them in random bases. They keep the matching positions and check for errors. An eavesdropper who measures the qubits causes errors that reveal her.

**Concepts:** qubits, superposition, measurement, bases, X and H gates.
**Tools:** Python, Qiskit 2.6.3, Qiskit Aer 0.18.4, NumPy, Matplotlib.

**Results:** no errors without an eavesdropper; 25.9% errors with full interception (theory 25%); comparing 20 bits caught her in 99.6% of 500 trials.

**Limits:** simulation only, one type of attack, no error correction, privacy amplification or authentication.

**AI use:** Claude (Anthropic) assisted with code, documents and slides.
