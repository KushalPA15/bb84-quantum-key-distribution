"""Tests that compare simulated results with theory.

The allowed ranges are about 4 standard deviations wide, because quantum
measurement results are random and change a little with the seed.
"""

from bb84_protocol import calculate_qber, check_and_make_key, send_qubits


def test_half_the_qubits_are_kept(record):
    share = send_qubits(2000, 100).matching.mean()
    record("Result: about half the bases match", "2000 qubits", "50% +/- 4.5%",
           f"{share:.1%}", abs(share - 0.5) < 0.045)


def test_no_eve_no_errors(record):
    t = send_qubits(2000, 200)
    q = calculate_qber(t.alice_key, t.bob_key)
    record("Result: no Eve and no noise gives no errors", "2000 qubits", "0%",
           f"{q:.1%}", q == 0)


def test_full_eve_gives_25_percent(record):
    t = send_qubits(4000, 300, eve_fraction=1)
    q = calculate_qber(t.alice_key, t.bob_key)
    record("Result: full interception gives 25% errors", "4000 qubits",
           "25% +/- 4%", f"{q:.1%}", abs(q - 0.25) < 0.04)


def test_eve_knows_75_percent(record):
    t = send_qubits(4000, 400, eve_fraction=1)
    k = (t.eve_key == t.alice_key).mean()
    record("Result: Eve reads about 75% of the key", "4000 qubits",
           "75% +/- 4%", f"{k:.1%}", abs(k - 0.75) < 0.04)


def test_noise_gives_half_its_level(record):
    t = send_qubits(4000, 500, noise_level=0.2)
    q = calculate_qber(t.alice_key, t.bob_key)
    record("Result: 20% depolarising noise gives 10% errors", "4000 qubits",
           "10% +/- 3%", f"{q:.1%}", abs(q - 0.10) < 0.03)


def test_eve_is_rejected(record):
    out = check_and_make_key(send_qubits(2000, 600, eve_fraction=1), 200, 600)
    record("Result: key is rejected when Eve listens", "200-bit sample",
           "rejected", "accepted" if out["accepted"] else "rejected",
           not out["accepted"])
