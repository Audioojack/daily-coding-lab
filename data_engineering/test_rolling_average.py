"""AI-assisted exercise: rolling averages in O(n) time."""
from collections import deque
import unittest


def rolling_average(values, window):
    """Yield averages of complete windows; reject invalid window sizes."""
    if type(window) is not int or window < 1:
        raise ValueError("window must be a positive integer")
    buffer = deque()
    total = 0
    for value in values:
        buffer.append(value)
        total += value
        if len(buffer) > window:
            total -= buffer.popleft()
        if len(buffer) == window:
            yield total / window


class TestRollingAverage(unittest.TestCase):
    def test_normal(self):
        self.assertEqual(list(rolling_average([1, 2, 3, 4], 3)), [2, 3])

    def test_stream(self):
        self.assertEqual(list(rolling_average(iter([2, -2, 6]), 2)), [0, 2])

    def test_short_input(self):
        self.assertEqual(list(rolling_average([1], 2)), [])

    def test_invalid_window(self):
        for window in (0, -1, True, 1.5):
            with self.subTest(window=window), self.assertRaises(ValueError):
                list(rolling_average([], window))


if __name__ == "__main__":
    unittest.main()
