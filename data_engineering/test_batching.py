"""AI-assisted exercise: batch streaming records without loading the entire input.

Useful for database inserts and API requests. O(n) time, O(size) auxiliary
space; the final partial batch is retained. Run with python test_batching.py.
"""
from itertools import islice
import unittest


def batched(records, size):
    """Yield nonempty tuples of at most size records, consuming input lazily."""
    if type(size) is not int or size < 1:
        raise ValueError("size must be a positive integer")
    iterator = iter(records)
    while True:
        batch = tuple(islice(iterator, size))
        if not batch:
            return
        yield batch


class TestBatching(unittest.TestCase):
    def test_partial_batch(self):
        self.assertEqual(list(batched(range(5), 2)), [(0, 1), (2, 3), (4,)])

    def test_exact_multiple(self):
        self.assertEqual(list(batched(range(4), 2)), [(0, 1), (2, 3)])

    def test_empty(self):
        self.assertEqual(list(batched([], 3)), [])

    def test_lazy_consumption(self):
        source = iter(range(5))
        batches = batched(source, 2)
        self.assertEqual(next(batches), (0, 1))
        self.assertEqual(next(source), 2)
        self.assertEqual(list(batches), [(3, 4)])

    def test_invalid_size(self):
        for size in (0, -1, True, 1.5):
            with self.subTest(size=size), self.assertRaises(ValueError):
                list(batched([], size))


if __name__ == "__main__":
    unittest.main()
