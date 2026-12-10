"""AI-assisted exercise: lazily merge sorted event streams.

Each stream must already be sorted by timestamp. Equal timestamps retain
stream order, then input order. O(N log k) time and O(k) auxiliary space
for N events across k streams. Run this file directly to execute tests.
"""
import heapq
import unittest


def merge_events(*streams):
    """Yield (timestamp, payload) pairs without comparing payloads."""
    yield from heapq.merge(*streams, key=lambda event: event[0])


class TestMergeEvents(unittest.TestCase):
    def test_interleaved(self):
        self.assertEqual(list(merge_events([(1, 'a'), (4, 'd')], [(2, 'b'), (3, 'c')])),
                         [(1, 'a'), (2, 'b'), (3, 'c'), (4, 'd')])

    def test_ties_with_unorderable_payloads(self):
        a, b, c = (1, {'a': 1}), (1, {'b': 2}), (1, {'c': 3})
        self.assertEqual(list(merge_events([a, b], [c])), [a, b, c])

    def test_empty(self):
        self.assertEqual(list(merge_events([], [])), [])
        self.assertEqual(list(merge_events()), [])

    def test_lazy(self):
        seen = []
        def source():
            for i in range(100):
                seen.append(i)
                yield i, str(i)
        result = merge_events(source(), [(200, 'end')])
        self.assertEqual(seen, [])
        self.assertEqual(next(result), (0, '0'))
        self.assertEqual(seen, [0])


if __name__ == '__main__':
    unittest.main()
