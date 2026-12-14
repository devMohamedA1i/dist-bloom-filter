"""Bloom and counting Bloom filters with optimal sizing."""

from __future__ import annotations

import hashlib
import math


def optimal_params(n, false_positive_rate=0.01):
    if n <= 0 or not 0 < false_positive_rate < 1:
        raise ValueError("invalid n or false positive rate")
    m = math.ceil(-n * math.log(false_positive_rate) / (math.log(2) ** 2))
    k = max(1, round((m / n) * math.log(2)))
    return {"bits": m, "hashes": k, "expected_items": n, "false_positive_rate": false_positive_rate}


def _hashes(item, bits, count):
    digest = hashlib.sha256(str(item).encode()).digest()
    h1 = int.from_bytes(digest[:8], "big")
    h2 = int.from_bytes(digest[8:16], "big") or 1
    return [(h1 + i * h2) % bits for i in range(count)]


class BloomFilter:
    def __init__(self, expected_items=1000, false_positive_rate=0.01, bits=None, hashes=None):
        if bits is None or hashes is None:
            params = optimal_params(expected_items, false_positive_rate)
            bits = params["bits"]
            hashes = params["hashes"]
        self.bits = int(bits)
        self.hashes = int(hashes)
        self._data = bytearray((self.bits + 7) // 8)
        self.added = 0

    def add(self, item):
        for pos in _hashes(item, self.bits, self.hashes):
            self._data[pos // 8] |= 1 << (pos % 8)
        self.added += 1

    def __contains__(self, item):
        return all(
            self._data[pos // 8] >> (pos % 8) & 1 for pos in _hashes(item, self.bits, self.hashes)
        )

    def false_positive_estimate(self):
        set_bits = sum(bin(b).count("1") for b in self._data)
        return round((set_bits / self.bits) ** self.hashes, 6)

    def to_bytes(self):
        header = f"{self.bits}:{self.hashes}:{self.added}\n".encode()
        return header + bytes(self._data)

    @classmethod
    def from_bytes(cls, raw):
        header, _, payload = bytes(raw).partition(b"\n")
        bits, hashes, added = (int(x) for x in header.decode().split(":"))
        filt = cls(bits=bits, hashes=hashes)
        filt._data = bytearray(payload)
        filt.added = added
        return filt


class CountingBloomFilter(BloomFilter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._counters = [0] * self.bits

    def add(self, item):
        for pos in _hashes(item, self.bits, self.hashes):
            self._counters[pos] += 1
        self.added += 1

    def remove(self, item):
        if item not in self:
            return False
        for pos in _hashes(item, self.bits, self.hashes):
            self._counters[pos] = max(0, self._counters[pos] - 1)
        self.added -= 1
        return True

    def count(self, item):
        return min(self._counters[pos] for pos in _hashes(item, self.bits, self.hashes))

    def __contains__(self, item):
        return self.count(item) > 0
