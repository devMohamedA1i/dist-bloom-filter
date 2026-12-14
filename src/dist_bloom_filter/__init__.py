"""Bloom and counting Bloom filters."""

from .core import BloomFilter, CountingBloomFilter, optimal_params

__version__ = "0.1.0"
__all__ = ["BloomFilter", "CountingBloomFilter", "optimal_params"]
