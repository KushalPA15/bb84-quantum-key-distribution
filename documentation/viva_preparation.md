# Viva preparation

Practise saying these in your own words.

## One-minute introduction
"My project is about sharing a secret key safely. If we send a key on a normal channel, someone can copy it and we will never know. I simulated BB84, a protocol that sends the key as qubits. When a third person, called Eve, measures the qubits, she disturbs some of them and leaves errors. I built the circuits in Qiskit and ran them on a simulator. Without Eve there were no errors. With Eve on every qubit, 25.9% of the bits were wrong, close to the 25% that theory predicts. So Alice and Bob know the channel is not safe and reject the key."

## Three-minute explanation
1. **Problem (30 seconds).** Encryption needs a shared key. A classical key can be copied silently.
2. **Idea (45 seconds).** Alice writes each bit in one of two bases, Z or X, chosen at random. Bob also picks a basis at random. If the bases match he gets the right bit. If not, his bit is random. They tell each other the bases and keep only the matches.
3. **Eve (30 seconds).** Eve does not know the basis. When she guesses wrong, the qubit collapses to the wrong state, and Bob may get the wrong bit. This gives 25% errors.
4. **What I did (30 seconds).** Six experiments in Qiskit Aer: basis behaviour, no Eve, full Eve, number of bits to compare, noise, and partial listening.
5. **Results (30 seconds).** 0% errors without Eve, 25.9% with Eve, and 99.6% detection with 20 compared bits.
6. **Limits (15 seconds).** It is a simulation, noise looks like Eve, and Eve can hide by listening less.

## Detailed technical explanation

**Circuit.** One qubit starts as |0>. Alice applies X for bit 1 and H for the X basis. Eve, if present, applies H for the X basis, measures, and applies H again to re-encode. The I gate stands for the channel. Bob applies H for the X basis and measures.

**Code.** `send_qubits()` creates random bits and bases, builds one circuit per qubit and runs each once. `check_and_make_key()` compares 200 random bits, rejects the key above 11%, and removes the revealed bits. `experiments.py` repeats this in different conditions.

**Results.**

| Finding | Measured | Theory |
|---|---|---|
| Errors without Eve | 0.0% | 0% |
| Errors with full Eve | 25.9% | 25% |
| Eve's correct bits | 75.7% | 75% |
| Caught with 10 bits | 94.8% | 94.4% |
| Caught with 20 bits | 99.6% | 99.7% |

**Why Qiskit?** It is free, works in Python, draws circuits, and includes a simulator with noise.

**Why a simulator?** It is repeatable, needs no queue, and lets us control noise and Eve.

The concepts and gates are explained one by one in `quantum_concepts.md`.

## What I personally learned
Only you can write this. Answer these in your own words before the viva:

- Which idea was hardest at first, and what made it clear?
- What happened when you changed `SEED` in `main.py` and ran it again?
- What happened when you changed the number of qubits, `n`, in experiment 3?
- What surprised you in the results?

## Possible questions and answers

**1. What is quantum computing?**
Computing that uses quantum physics. It stores information in qubits instead of ordinary bits.

**2. What is a qubit?**
The basic unit of quantum information. It can be 0, 1 or a superposition of both.

**3. What is superposition?**
A state that combines 0 and 1. Measuring it gives one definite result.

**4. What is entanglement?**
A link between two or more qubits, where their results are connected more strongly than ordinary objects allow. My project does not use it.

**5. What is a Hadamard gate?**
It turns |0> into |+> and |1> into |->. In my project it switches between the Z and X bases.

**6. What is an X gate?**
It flips |0> to |1>. Alice uses it to write bit 1.

**7. What is a CNOT gate?**
A two-qubit gate that flips the second qubit when the first is 1. It can create entanglement. My circuits have one qubit, so I do not use it.

**8. What is quantum measurement?**
Reading a qubit. It gives 0 or 1 and collapses the superposition.

**9. What is a measurement basis?**
The question we ask the qubit. The Z basis separates |0> and |1>. The X basis separates |+> and |->.

**10. What is Qiskit?**
An open-source Python toolkit, started by IBM, for building and running quantum circuits.

**11. What is a quantum simulator?**
A normal program that calculates how qubits would behave. I used Qiskit Aer.

**12. Why did you not use a real quantum computer?**
A simulator is free, repeatable and lets me turn noise on and off. That makes it easier to compare with theory.

**13. What is the purpose of this project?**
To show that two people can share a key and detect someone listening, using quantum measurement.

**14. What is BB84?**
A quantum key distribution protocol published by Bennett and Brassard in 1984.

**15. Explain your quantum circuit.**
Alice uses X for the bit and H for the basis. The I gate is the channel. Bob uses H if he picks the X basis, then measures. Eve, if present, measures in the middle.

**16. What is sifting?**
Keeping only the positions where Alice and Bob used the same basis. About half remain.

**17. Do they reveal the key when they compare bases?**
No. They announce only the bases, not the bits, and only after Bob has measured.

**18. What is QBER?**
Quantum bit error rate: wrong bits divided by compared bits.

**19. Why is the QBER 25% with Eve?**
She picks the wrong basis half the time, and then Bob is wrong half the time. Half of a half is 25%.

**20. Your result was 25.9%, not 25%. Why?**
I compared 1001 bits, so there is random variation. The 95% range is about ±2.7%, and 25% is inside it.

**21. Why can Eve not copy the qubit?**
The no-cloning rule says an unknown quantum state cannot be copied perfectly.

**22. How much does Eve learn?**
About 75% of the bits if she intercepts everything: the half she reads in the right basis plus half of the rest by luck. I measured 75.7%.

**23. How many bits must be compared to catch her?**
On a perfect channel, the chance is 1 - (3/4)^k. With 20 bits theory gives 99.7%, and I measured 99.6%.

**24. Why is the limit 11%?**
Shor and Preskill's proof shows BB84 can be secure while errors are below about 11%. Above it, this method cannot guarantee a safe key.

**25. How do you tell noise from Eve?**
You cannot tell from the error rate alone. To be safe, all errors are treated as if Eve caused them.

**26. Can Eve avoid being caught?**
She can listen to fewer qubits. At 40% I measured 10.9% errors, which is under the limit. Real systems use privacy amplification to remove what she learned.

**27. Why run each circuit only once?**
In real BB84 each qubit is sent once and measured once. I use 1024 shots only in experiment 1, to show the probabilities.

**28. Why do you use a seed?**
So anyone running the code with the same versions gets the same results.

**29. How was the message encrypted?**
With a one-time pad: each message bit is XORed with a key bit. XOR with the same key again gives the message back.

**30. Does BB84 encrypt the message?**
No. BB84 only creates the shared key. A normal method then uses the key.

**31. Did you show quantum advantage?**
No. The project shows a security property, not faster computing.

**32. What are the project limitations?**
It is a simulation with one type of attack, and it has no error correction, privacy amplification or authentication.

**33. Did you use AI?**
Yes. I used Claude to help with the code, documents and slides, and I have acknowledged it. (Then say honestly what you ran, checked and changed.)

## Draw this on paper
Practise drawing the circuit for bit 1, both bases X: `|0> - X - H - (channel) - H - measure`. Say the state after each gate: |1>, |->, |->, |1>.
