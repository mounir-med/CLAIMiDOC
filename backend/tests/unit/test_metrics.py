import math

from app.rag.metrics import mrr_at_k, ndcg_at_k, percentile


def test_ndcg_mrr():
    assert ndcg_at_k(["a", "b"], {"a"}) == 1.0
    assert math.isclose(ndcg_at_k(["x", "a"], {"a"}), 1 / math.log2(3))
    assert ndcg_at_k(["x"], {"a"}) == 0.0
    assert mrr_at_k(["x", "y", "a"], {"a"}) == 1 / 3 and mrr_at_k(["x"] * 12 + ["a"], {"a"}, 10) == 0.0


def test_percentile():
    assert percentile([1, 2, 3, 4, 100], 50) == 3 and percentile([1, 2, 3, 4, 100], 95) == 100 and percentile([], 50) == 0.0
