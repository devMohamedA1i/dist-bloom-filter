# dist-bloom-filter

Space-efficient Bloom and counting Bloom filters with optimal bit/hash sizing, double hashing, and binary serialization. Written in Python for distributed systems, queues, and resilience, it runs locally and its test suite is fully testable offline.

## Problem

Membership checks at scale cannot store every key. Bloom filters trade a tunable false-positive rate for bits per item; counting variants support deletion.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Size a filter for 10k items at 1% FP:

```bash
dist-bloom-filter size --n 10000 --fp 0.01 --json
```

3. Demo membership over stdin words:

```bash
printf "alpha\nbeta\n" | dist-bloom-filter demo --n 100
```

## Architecture

Sizing uses `m = -n ln p / (ln 2)^2` and `k = (m/n) ln 2`. Hashing derives k positions from one SHA-256 via double hashing (Kirsch–Mitzenmacher). Counting Bloom keeps per-bit counters for `remove` and approximate counts.

## Usage

```python
from dist_bloom_filter import BloomFilter

filt = BloomFilter(expected_items=1000)
filt.add("user:42")
print("user:42" in filt)
```

CLI commands: `size --n N [--fp P] [--json]` and `demo [--n N] [--counting] [--json]` (words on stdin).

## License

Apache-2.0. See [LICENSE](LICENSE).
