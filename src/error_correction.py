"""
error_correction.py - make Bob's key identical to Alice's (information
reconciliation) using a simplified version of the Cascade protocol.

Why is this needed? Channel noise (and Eve) flip some of Bob's sifted bits.
The keys must be identical before they can be used.

How Cascade works (Brassard and Salvail, 1993), simplified:

  Pass 1: split the key into blocks of size k1 (about 0.73 / QBER).
          For each block Alice announces its PARITY (XOR of its bits) over
          the public classical channel. Bob compares it with his own parity.
          A different parity means an odd number of errors in the block, so
          Bob finds one by BINARY SEARCH: Alice announces the parity of the
          first half, they keep the half whose parities differ, and repeat
          until one bit is left. Bob flips that bit.
  Pass 2+: shuffle the bit positions with a public random permutation and
          double the block size (capped at n/4 so short keys still get
          several blocks per pass). Errors that hid in pairs in pass 1 are
          now likely to be separated.
  Cascade effect: correcting a bit changes the parity of the blocks that
          contain it in EARLIER passes. Those blocks now show a parity
          mismatch, so they are searched again; this finds the hidden partner
          error. This back-tracking is what gives Cascade its name.

Finally both sides compare a short hash of their keys to check that no
errors remain.

Every parity announced is PUBLIC, so Eve learns those bits of information.
We count them in `bits_revealed`; privacy amplification later subtracts them
from the key length.
"""

from dataclasses import dataclass

import numpy as np

from privacy_amplification import toeplitz_hash


@dataclass
class ReconciliationResult:
    alice_key: np.ndarray
    bob_key_before: np.ndarray
    bob_key_after: np.ndarray
    bits_revealed: int               # parities sent over the public channel
    parity_checks: int               # top-level block parity comparisons
    binary_search_steps: int
    corrected_positions: list        # where Bob flipped a bit, in order
    passes: int
    initial_block_size: int
    verified: bool                   # did the final hash comparison agree?
    verification_bits: int           # length of that comparison hash

    # Ground truth below is only known in a simulation.
    @property
    def errors_before(self):
        return int(np.sum(self.alice_key != self.bob_key_before))

    @property
    def errors_after(self):
        return int(np.sum(self.alice_key != self.bob_key_after))

    @property
    def errors_corrected(self):
        return len(self.corrected_positions)

    @property
    def success(self):
        return self.errors_after == 0


def _parity(bits, positions):
    return int(bits[positions].sum() & 1)


def initial_block_size(qber, n):
    """The usual Cascade choice k1 = 0.73 / QBER, kept between 4 and n."""
    if not isinstance(n, (int, np.integer)) or isinstance(n, bool) or n < 1:
        raise ValueError("n must be a positive integer.")
    if not isinstance(qber, (int, float, np.integer, np.floating)) \
            or isinstance(qber, bool) or not np.isfinite(qber) \
            or not 0.0 <= qber <= 0.5:
        raise ValueError("qber must be a finite number from 0 to 0.5.")
    if qber <= 0:
        return max(1, n)
    return int(min(n, max(4, round(0.73 / qber))))


def cascade_reconcile(alice_key, bob_key, qber_estimate, seed, passes=6,
                      verification_bits=32):
    """Correct Bob's key towards Alice's with a simplified Cascade.

    alice_key, bob_key : equal-length bit arrays (the remaining sifted keys)
    qber_estimate      : QBER measured on the public sample; sets block size
    seed               : seed of the public random permutations
    passes             : number of Cascade passes (block size doubles each)
    verification_bits  : length of the final Toeplitz hash compared publicly

    Only Bob's copy is modified; Alice's key is the reference.
    """
    alice = np.asarray(alice_key, dtype=np.uint8)
    bob = np.asarray(bob_key, dtype=np.uint8).copy()
    if alice.ndim != 1 or bob.ndim != 1 or alice.size != bob.size:
        raise ValueError("Keys must be one-dimensional and the same length.")
    if alice.size == 0:
        raise ValueError("Cannot reconcile an empty key.")
    if not np.isin(alice, (0, 1)).all() or not np.isin(bob, (0, 1)).all():
        raise ValueError("Keys must contain only 0 and 1.")
    if not isinstance(seed, (int, np.integer)) or isinstance(seed, bool) \
            or seed < 0:
        raise ValueError("seed must be a non-negative integer.")
    if not isinstance(passes, (int, np.integer)) or isinstance(passes, bool) \
            or passes < 1:
        raise ValueError("passes must be a positive integer.")
    if not isinstance(verification_bits, (int, np.integer)) \
            or isinstance(verification_bits, bool) or verification_bits < 1:
        raise ValueError("verification_bits must be a positive integer.")

    n = alice.size
    bob_before = bob.copy()
    rng = np.random.default_rng(seed)
    k1 = initial_block_size(qber_estimate, n)

    all_blocks = []          # all_blocks[p][b] = positions in block b of pass p
    block_of = []            # block_of[p][position] = block number in pass p
    alice_parity = {}        # parities Alice has already announced
    revealed = checks = steps = 0
    corrected = []

    def binary_search(positions):
        nonlocal revealed, steps
        while len(positions) > 1:
            half = positions[: len(positions) // 2]
            revealed += 1                      # Alice announces this parity
            steps += 1
            if _parity(alice, half) != _parity(bob, half):
                positions = half
            else:
                positions = positions[len(positions) // 2:]
        return int(positions[0])

    for p in range(passes):
        order = np.arange(n) if p == 0 else rng.permutation(n)
        # Blocks double each pass but are capped at a quarter of the key, so
        # every pass still has several blocks that can separate error pairs.
        size = min(max(1, n // 4), k1 * 2 ** p)
        blocks = [order[s:s + size] for s in range(0, n, size)]
        lookup = np.empty(n, dtype=int)
        for b, positions in enumerate(blocks):
            lookup[positions] = b
        all_blocks.append(blocks)
        block_of.append(lookup)

        queue = [(p, b) for b in range(len(blocks))]
        while queue:
            q, b = queue.pop()
            positions = all_blocks[q][b]
            if (q, b) not in alice_parity:
                alice_parity[(q, b)] = _parity(alice, positions)
                revealed += 1
                checks += 1
            if alice_parity[(q, b)] == _parity(bob, positions):
                continue
            pos = binary_search(positions)
            bob[pos] ^= 1
            corrected.append(pos)
            # Cascade effect: this flip changes the parity of the block that
            # holds `pos` in every other pass so far; re-check those blocks.
            for r in range(p + 1):
                if r != q:
                    queue.append((r, int(block_of[r][pos])))

    # Final check: compare a short public hash of both keys.
    tag_len = min(verification_bits, n)
    tag_seed = int(rng.integers(0, 2**31))
    verified = bool(np.array_equal(toeplitz_hash(alice, tag_len, tag_seed),
                                   toeplitz_hash(bob, tag_len, tag_seed)))
    revealed += tag_len

    return ReconciliationResult(
        alice_key=alice, bob_key_before=bob_before, bob_key_after=bob,
        bits_revealed=revealed, parity_checks=checks,
        binary_search_steps=steps, corrected_positions=corrected,
        passes=passes, initial_block_size=k1, verified=verified,
        verification_bits=tag_len,
    )
