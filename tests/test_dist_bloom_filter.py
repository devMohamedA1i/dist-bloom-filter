from dist_bloom_filter import BloomFilter, CountingBloomFilter, optimal_params
from dist_bloom_filter.cli import main


def test_optimal_sizing():
    params = optimal_params(1000, 0.01)
    assert params["bits"] > 9000
    assert 6 <= params["hashes"] <= 8


def test_membership_no_false_negatives():
    filt = BloomFilter(expected_items=100)
    for i in range(100):
        filt.add(f"item-{i}")
    assert all(f"item-{i}" in filt for i in range(100))
    missing = sum(1 for i in range(1000, 2000) if f"item-{i}" in filt)
    assert missing < 50


def test_counting_remove():
    filt = CountingBloomFilter(expected_items=100)
    filt.add("x")
    filt.add("x")
    assert filt.count("x") == 2
    assert filt.remove("x") is True
    assert filt.count("x") == 1
    assert "x" in filt


def test_serialize_roundtrip():
    filt = BloomFilter(expected_items=50)
    filt.add("hello")
    restored = BloomFilter.from_bytes(filt.to_bytes())
    assert "hello" in restored
    assert restored.bits == filt.bits


def test_cli(capsys):
    assert main(["size", "--n", "1000", "--json"]) == 0
    assert '"bits"' in capsys.readouterr().out
