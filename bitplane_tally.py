"""Exact weighted bit-column tallies, with ties returned as masks.

Treat each nonnegative input mask as a row of Boolean flags. Bit zero
represents the first column. No per-column loop is needed for adding a
row, selecting a threshold set, or locating an extremum.

>>> t = Tally(5)
>>> t.add(0b00111, 2)
>>> t.add(0b11010)
>>> [t[i] for i in range(5)]
[2, 3, 2, 1, 1]
>>> t.minimum()
(1, 24)
>>> t.maximum()
(3, 2)
>>> bin(t.at_least(2))
'0b111'
"""


def _natural(value, name):
    if type(value) is not int:
        raise TypeError(f"{name} must be a plain integer")
    if value < 0:
        raise ValueError(f"{name} must be nonnegative")
    return value


class Tally:
    """A streaming count vector of a fixed positive width.

    The low plane stores all the units digits, the next stores all the
    twos digits, and so on. A single Python integer holds each plane.
    No counter saturates. Inputs are validated before mutation.
    """
    __slots__ = ("_width", "_full", "_planes")

    def __init__(self, width):
        if not _natural(width, "width"):
            raise ValueError("width must be positive")
        self._width = width
        self._full = (1 << width) - 1
        self._planes = []

    @property
    def width(self):
        return self._width

    def add(self, mask, weight=1):
        """Increase every selected column by a nonnegative integer weight."""
        _natural(mask, "mask")
        _natural(weight, "weight")
        if mask > self._full:
            raise ValueError("mask contains columns outside this tally")
        if not mask or not weight:
            return
        # Bits set in both operands propagate up by one plane, never sideways.
        planes = self._planes
        carry = 0
        pos = 0
        while weight or carry:
            if pos == len(planes):
                planes.append(0)
            a = planes[pos]
            b = mask if weight & 1 else 0
            t = a ^ b
            planes[pos] = t ^ carry
            carry = (a & b) | (t & carry)
            weight >>= 1
            pos += 1

    def __getitem__(self, index):
        """Return one exact count. Negative indices are not accepted."""
        if type(index) is not int:
            raise TypeError("index must be a plain integer")
        if not 0 <= index < self._width:
            raise IndexError("column outside this tally")
        return sum(((plane >> index) & 1) << p
                   for p, plane in enumerate(self._planes))

    def at_least(self, threshold):
        """Return the mask of all columns with count >= threshold."""
        _natural(threshold, "threshold")
        if threshold.bit_length() > len(self._planes):
            return 0
        # Lower-digit comparison is used only when the current digits tie.
        accept = self._full
        for plane in self._planes:
            if threshold & 1:
                accept &= plane
            else:
                accept |= plane
            threshold >>= 1
        return accept

    def _extreme(self, largest):
        live = self._full
        value = 0
        for plane in reversed(self._planes):
            preferred = live & (plane if largest else ~plane)
            value <<= 1
            if preferred:
                live = preferred
                value |= int(largest)
            else:
                value |= int(not largest)
        return value, live

    def minimum(self):
        """Return (minimum count, mask of every minimizing column)."""
        return self._extreme(False)

    def maximum(self):
        """Return (maximum count, mask of every maximizing column)."""
        return self._extreme(True)
