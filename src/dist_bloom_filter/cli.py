"""CLI for dist-bloom-filter."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core import BloomFilter, CountingBloomFilter, optimal_params


def build_parser():
    p = argparse.ArgumentParser(
        prog="dist-bloom-filter", description="Size and demo Bloom filters."
    )
    sub = p.add_subparsers(dest="command", required=True)
    size = sub.add_parser("size", help="optimal sizing for n and fp rate")
    size.add_argument("--n", type=int, required=True)
    size.add_argument("--fp", type=float, default=0.01)
    size.add_argument("--json", action="store_true")
    demo = sub.add_parser("demo", help="add words and check membership")
    demo.add_argument("--n", type=int, default=1000)
    demo.add_argument("--counting", action="store_true")
    demo.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.command == "size":
        result = optimal_params(args.n, args.fp)
        print(
            json.dumps(result, indent=2)
            if args.json
            else f"bits={result['bits']} hashes={result['hashes']}"
        )
        return 0
    cls = CountingBloomFilter if args.counting else BloomFilter
    filt = cls(expected_items=args.n)
    words = [line.strip() for line in sys.stdin.read().splitlines() if line.strip()]
    for word in words:
        filt.add(word)
    probes = {"present": words[:1], "absent_probe": ["definitely-not-added"]}
    result = {
        "added": len(words),
        "present_found": [w in filt for w in probes["present"]],
        "fp_estimate": filt.false_positive_estimate(),
    }
    print(json.dumps(result, indent=2) if args.json else result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
