"""
Tests for forecast() refinement levels and accuracy guarantees.

Validates v0.2.0 contract compliance per docs/0.2.0/part_2.md and part_6.md.
"""

import pytest

from lulzprime import forecast


class TestForecastRefinementLevels:
    """Test refinement_level parameter and level-specific behavior."""

    def test_level_1_backward_compatibility(self):
        """Level 1 must maintain v0.1.2 behavior (contract requirement)."""
        # Test default parameter (refinement_level=1 is default)
        result_default = forecast(1000000)
        result_explicit = forecast(1000000, refinement_level=1)
        assert result_default == result_explicit

        assert result_default == 15_441_302

    def test_level_2_improved_accuracy(self):
        """Check the documented level 2 estimate at rank one million."""
        result = forecast(1_000_000, refinement_level=2)
        assert result == 15_486_599
        assert abs(result - 15_485_863) / 15_485_863 < 0.002

    def test_level_2_better_than_level_1(self):
        """Check the relative errors at rank ten million."""
        n = 10_000_000
        actual = 179_424_673  # p_10^7

        result_l1 = forecast(n, refinement_level=1)
        result_l2 = forecast(n, refinement_level=2)

        error_l1 = abs(result_l1 - actual) / actual
        error_l2 = abs(result_l2 - actual) / actual

        # Level 2 must have smaller error
        assert error_l2 < error_l1

        assert error_l2 < 0.002

    def test_level_3_uses_additional_term(self):
        """The third term is implemented; it need not improve the estimate."""
        assert forecast(1_000_000, refinement_level=3) == 15_492_205

    def test_invalid_refinement_level_rejected(self):
        """refinement_level must be 1, 2, or 3 (contract requirement)."""
        with pytest.raises(ValueError, match="refinement_level must be 1, 2, or 3"):
            forecast(1000, refinement_level=0)

        with pytest.raises(ValueError, match="refinement_level must be 1, 2, or 3"):
            forecast(1000, refinement_level=4)

        with pytest.raises(ValueError, match="refinement_level must be 1, 2, or 3"):
            forecast(1000, refinement_level=-1)


class TestForecastDeterminism:
    """Test deterministic behavior across refinement levels."""

    def test_determinism_level_1(self):
        """Level 1 must be deterministic."""
        result1 = forecast(100000, refinement_level=1)
        result2 = forecast(100000, refinement_level=1)
        assert result1 == result2

    def test_determinism_level_2(self):
        """Level 2 must be deterministic."""
        result1 = forecast(100000, refinement_level=2)
        result2 = forecast(100000, refinement_level=2)
        assert result1 == result2

    def test_different_levels_different_results(self):
        """Different refinement levels must produce different results for large n."""
        n = 1000000
        result_l1 = forecast(n, refinement_level=1)
        result_l2 = forecast(n, refinement_level=2)

        # Should differ for large n
        assert result_l1 != result_l2


class TestForecastSmallIndices:
    """Test that small indices use hardcoded values regardless of level."""

    def test_small_indices_exact(self):
        """Small indices should use exact hardcoded values."""
        # First 10 primes: 2, 3, 5, 7, 11, 13, 17, 19, 23, 29
        assert forecast(1) == 2
        assert forecast(2) == 3
        assert forecast(10) == 29

    def test_small_indices_independent_of_level(self):
        """Small indices should be same across refinement levels."""
        for n in [1, 5, 10, 20]:
            result_l1 = forecast(n, refinement_level=1)
            result_l2 = forecast(n, refinement_level=2)
            # Should be identical (uses hardcoded table)
            assert result_l1 == result_l2


class TestForecastAccuracyBounds:
    """Check forecast errors at specific reference ranks."""

    def test_level_1_accuracy_at_10e6(self):
        """Level 1: <0.3% error for n = 10^6."""
        n = 1_000_000
        actual = 15_485_863  # Known p_10^6
        result = forecast(n, refinement_level=1)

        relative_error = abs(result - actual) / actual
        assert relative_error < 0.003  # <0.3%

    def test_level_2_accuracy_at_10e8(self):
        """Level 2: <0.2% error for n = 10^8."""
        n = 100_000_000
        actual = 2_038_074_743  # Known p_10^8
        result = forecast(n, refinement_level=2)

        relative_error = abs(result - actual) / actual
        assert relative_error < 0.002  # <0.2%

    def test_level_2_accuracy_at_10e9(self):
        """Level 2 maintains accuracy at 10^9."""
        n = 1_000_000_000
        actual = 22_801_763_489  # Known p_10^9
        result = forecast(n, refinement_level=2)

        relative_error = abs(result - actual) / actual
        assert relative_error < 0.0002  # <0.02%
