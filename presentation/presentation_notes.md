# Speaker notes

About 7 to 10 minutes in total. The same notes are inside the PowerPoint (View → Notes Page). Use your own words.

## Slide 1: Project Title
Good morning. My project simulates BB84, a way to share a secret key using qubits and to detect anyone who listens. I built it in Python with Qiskit.

## Slide 2: Problem Statement
To encrypt a message, both people need the same secret key. If we send the key on a normal channel, someone can copy it, and the copy leaves no trace. So the question is: can we share a key and also know whether someone listened?

## Slide 3: Project Overview
Alice sends random bits as qubits. Bob measures them. They keep the bits where they used the same basis and compare a sample. If there are too many errors, they reject the key. My goal was to build this and check the results against theory.

## Slide 4: Quantum Computing Concepts Used
There are four ideas. A qubit carries each bit. Superposition hides the bit from anyone who uses the wrong basis. Measurement disturbs the qubit, which exposes Eve. The X gate writes bit 1 and the H gate changes the basis. I do not use entanglement; basic BB84 does not need it.

## Slide 5: Tools and Technologies
I used Python and Qiskit to build circuits, and Qiskit Aer to simulate them. A simulator let me control noise and repeat each run. NumPy and Matplotlib handle numbers and charts, and pytest runs my 19 tests.

## Slide 6: System Architecture
Random bits and bases go in. The quantum part prepares, sends and measures one qubit per circuit. The classical part keeps matching bases and finds the error rate. The output is a key that is accepted or rejected.

## Slide 7: Methodology / Implementation
These are the six steps. The important point is that each circuit runs only once, because in real life each qubit is sent once. The error rate is wrong bits divided by compared bits.

## Slide 8: Code Explanation
This is the heart of the code. Alice uses X when the bit is 1 and H when the basis is X. If Eve is present, she measures in the middle. Bob uses H for the X basis and then measures. Barriers only separate the steps.

## Slide 9: Quantum Circuit
The top circuit has no Eve: X, H, the channel, then Bob's H brings the qubit back to 1, so he always gets 1. In the bottom circuit Eve measures in the wrong basis. The superposition is lost, and Bob's answer becomes random.

## Slide 10: Results and Outputs
On the left are measurement counts for the plus state. With the matching basis all 1024 results were 0. With the other basis they were about half and half. On the right are the error rates: zero without Eve and 25.9% with Eve on every qubit. Theory says 25%, which is inside my margin of 2.7%.

## Slide 11: Observations and Learnings
Comparing more bits makes it harder for Eve to hide. With 10 bits she was caught in 94.8% of trials, and with 20 bits in 99.6%. The points follow the theory curve closely. They are not exact because measurement is random. (Add one thing you personally learned.)

## Slide 12: Challenges and Limitations
Noise also creates errors, so I use the 11% limit and reject the key whatever the cause. The chart shows another limit: when Eve listened to 40% of the qubits, the error rate was 10.9%, just under the limit. Real systems shorten the key to remove what she learned. My project does not do that yet.

## Slide 13: Conclusion and Future Scope
I built BB84 from quantum circuits, and the results agree with theory. Next I could add error correction and privacy amplification, run on real hardware, and compare with E91, which uses entanglement. Quantum key distribution is relevant to banks, governments and data centres.

## Slide 14: References and Acknowledgement
These are my main sources: the original BB84 paper, first presented in Bangalore in 1984, the Shor-Preskill proof for the 11% limit, and the Qiskit documentation. I also used Claude, an AI assistant, and I acknowledge that. Thank you. I am happy to take questions.
