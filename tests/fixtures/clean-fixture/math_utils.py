"""
Clean mathematical utility functions with full type annotations and input validation.
"""
from typing import Sequence

def compute_average(numbers: Sequence[float]) -> float:
    """
    Computes the arithmetic mean of a sequence of numbers.
    Raises ValueError if sequence is empty.
    """
    if not numbers:
        raise ValueError("Cannot compute average of an empty sequence")
    return sum(numbers) / len(numbers)

def clamp(val: float, minimum: float, maximum: float) -> float:
    """
    Clamps a value within [minimum, maximum].
    Raises ValueError if minimum > maximum.
    """
    if minimum > maximum:
        raise ValueError(f"Minimum ({minimum}) cannot exceed maximum ({maximum})")
    return max(minimum, min(val, maximum))
