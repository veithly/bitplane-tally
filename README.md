# Bitplane Tally

Count weighted votes, overlaps, or flags across many columns packed into
integer masks. Ask which columns pass a threshold, or get **all ties** for
the minimum or maximum without unpacking every count. Pure Python 3.10+,
standard library only.

## Example: weighted availability

Four time slots are numbered from zero at the least significant bit.
Three people mark the slots they can attend. One vote has double weight.

```pycon
>>> from bitplane_tally import Tally
>>> slots = Tally(4)
>>> slots.add(0b0011, 2)
>>> slots.add(0b1100)
>>> slots.add(0b1111)
>>> list(slots)
[3, 3, 2, 2]
>>> best, tied = slots.maximum()
>>> best, bin(tied)
(3, '0b11')
>>> slots.minimum()
(2, 12)
>>> slots.at_least(4)
0

```

Copy `bitplane_tally.py` alongside your program. Width is positive, masks
fit that width, and weights and thresholds are nonnegative. All must be
plain integers (booleans are rejected). Zero weight does nothing. Indexing
is zero-based with no negative indexing. Before the first vote every
column ties at zero.

## How it works

Each binary digit of the counts occupies one plane, stored as a Python
integer. An XOR computes sum bits; majority computes carry bits for the
next plane. Carry never crosses from one column to a neighboring column.
The extreme finder reads planes most-significant first and keeps candidates
whose prefix is best so far. Threshold comparisons go in the opposite
direction, breaking ties with previously compared lower digits.

For width W and a peak count with B binary digits, storage is O(WB) bits
plus object overhead. Each query scans at most B planes. A nonzero update
visits the planes needed by the weight and its carries. A plane operation
is wide integer arithmetic, **not** constant time in W. For individual
counters or very sparse large indices, use a normal list or dictionary.
Bound widths and weights before accepting untrusted inputs.

## Tests

```sh
python -m unittest -q
python -m doctest README.md bitplane_tally.py
```

The suite checks exhaustive small streams, seeded differential cases,
long carry chains, high-index ties and validation failures.

MIT licensed.
