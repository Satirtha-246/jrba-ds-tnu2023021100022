# stats_utils.py - Nesavu Handlooms statistics helpers (written by the previous analyst)
import math
from statistics import NormalDist


def pct_change(old, new):
    """Percentage change from old to new, 1 decimal. pct_change(200, 250) -> 25.0"""
    return round((new - old) / old * 100, 1)


def sample_std(values):
    """Sample standard deviation (divide by n - 1), rounded to 3 decimals."""
    values = list(values)
    if len(values) < 2:
        raise ValueError("sample standard deviation needs at least two values")
    mean = sum(values) / len(values)
    variance = sum((value - mean) ** 2 for value in values) / (len(values) - 1)
    return round(math.sqrt(variance), 3)


def proportion_ci(successes, n, z=1.96):
    """95% confidence interval (low, high) for a proportion, each rounded to 4 decimals."""
    if n <= 0:
        raise ValueError("n must be positive")
    p = successes / n
    se = math.sqrt(p * (1 - p) / n)
    return round(p - z * se, 4), round(p + z * se, 4)


def two_sided_p(z):
    """Two-sided p-value for a z-score, rounded to 4 decimals. Works for negative z too."""
    return round(2 * NormalDist().cdf(-abs(z)), 4)


def bonferroni(p_values):
    """Bonferroni: multiply each p-value by the number of tests, cap at 1.0, 4 decimals."""
    number_of_tests = len(p_values)
    if number_of_tests == 0:
        return []
    return [
        round(min(1.0, p_value * number_of_tests), 4)
        for p_value in p_values
    ]


def mape(actual, forecast):
    """Mean absolute percentage error in %, 1 decimal. Skip weeks where actual is 0."""
    errors = [
        abs(a - f) / abs(a)
        for a, f in zip(actual, forecast)
        if a != 0
    ]
    if not errors:
        return float("nan")
    return round(sum(errors) / len(errors) * 100, 1)
