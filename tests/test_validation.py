import unittest
from trading_intelligence.validation import chronological_split, walk_forward_splits


class ValidationTests(unittest.TestCase):
    def test_chronological_split_has_no_overlap(self):
        data = list(range(100))
        train, validation, test = chronological_split(data)
        self.assertEqual(train, list(range(70)))
        self.assertEqual(validation, list(range(70, 85)))
        self.assertEqual(test, list(range(85, 100)))

    def test_split_rejects_invalid_fractions(self):
        with self.assertRaises(ValueError):
            chronological_split(list(range(10)), 0.8, 0.2)

    def test_walk_forward_windows_are_ordered(self):
        data = list(range(20))
        windows = walk_forward_splits(data, train_size=8, test_size=4, step_size=4)
        self.assertEqual(windows[0], (list(range(8)), list(range(8, 12))))
        self.assertEqual(windows[1], (list(range(4, 12)), list(range(12, 16))))
        self.assertEqual(windows[2], (list(range(8, 16)), list(range(16, 20))))

    def test_walk_forward_rejects_insufficient_data(self):
        with self.assertRaises(ValueError):
            walk_forward_splits([1, 2, 3], 3, 2)


if __name__ == "__main__":
    unittest.main()
