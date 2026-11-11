"""
Tests for clean math utilities using standard library unittest.
"""
import sys
import unittest
from pathlib import Path

# Add parent directory to sys.path
sys.path.insert(0, str(Path(__file__).parent))
from math_utils import compute_average, clamp

class TestMathUtils(unittest.TestCase):
    def test_compute_average_valid(self):
        self.assertEqual(compute_average([1.0, 2.0, 3.0]), 2.0)
        self.assertEqual(compute_average([10.0]), 10.0)

    def test_compute_average_empty(self):
        with self.assertRaises(ValueError):
            compute_average([])

    def test_clamp_valid(self):
        self.assertEqual(clamp(5.0, 0.0, 10.0), 5.0)
        self.assertEqual(clamp(-5.0, 0.0, 10.0), 0.0)
        self.assertEqual(clamp(15.0, 0.0, 10.0), 10.0)

    def test_clamp_invalid_bounds(self):
        with self.assertRaises(ValueError):
            clamp(5.0, 10.0, 0.0)

if __name__ == "__main__":
    unittest.main()
