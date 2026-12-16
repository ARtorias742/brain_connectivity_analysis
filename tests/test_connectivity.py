"""
Tests for connectivity.py — connectivity matrix computation.
"""

import numpy as np
import pytest

from brain_connectivity.connectivity import compute_connectivity, threshold_connectivity


class MockRaw:
    """Mock MNE Raw object."""

    def __init__(self, data: np.ndarray, sfreq: float = 100.0):
        self._data = data
        self.info = {"sfreq": sfreq}

    def get_data(self) -> np.ndarray:
        return self._data


class TestComputeConnectivity:
    """Test compute_connectivity function."""

    def test_correlation_symmetric(self):
        """Correlation matrix should be symmetric."""
        rng = np.random.default_rng(42)
        data = rng.normal(size=(10, 100))
        raw = MockRaw(data)
        labels = [f"ch{i}" for i in range(10)]

        conn = compute_connectivity(raw, labels, method="correlation")

        assert conn.shape == (10, 10)
        assert np.allclose(conn, conn.T, atol=1e-10)
        assert np.allclose(np.diag(conn), 1.0)

    def test_correlation_no_nan(self):
        """Output should have no NaN values."""
        rng = np.random.default_rng(42)
        data = rng.normal(size=(5, 50))
        raw = MockRaw(data)
        labels = [f"ch{i}" for i in range(5)]

        conn = compute_connectivity(raw, labels)

        assert not np.any(np.isnan(conn))
        assert not np.any(np.isinf(conn))

    def test_correlation_range(self):
        """Correlation values should be in [-1, 1]."""
        rng = np.random.default_rng(42)
        data = rng.normal(size=(8, 200))
        raw = MockRaw(data)
        labels = [f"ch{i}" for i in range(8)]

        conn = compute_connectivity(raw, labels)

        assert np.all(conn >= -1.0 - 1e-10)
        assert np.all(conn <= 1.0 + 1e-10)

    def test_labels_length_mismatch_raises(self):
        """Mismatched labels length should raise ValueError."""
        rng = np.random.default_rng(42)
        data = rng.normal(size=(5, 50))
        raw = MockRaw(data)
        labels = [f"ch{i}" for i in range(4)]  # Wrong length

        with pytest.raises(ValueError, match="labels.*must match"):
            compute_connectivity(raw, labels)

    def test_unknown_method_raises(self):
        """Unknown method should raise ValueError."""
        rng = np.random.default_rng(42)
        data = rng.normal(size=(5, 50))
        raw = MockRaw(data)
        labels = [f"ch{i}" for i in range(5)]

        with pytest.raises(ValueError, match="Unknown method"):
            compute_connectivity(raw, labels, method="unknown_method")

    def test_identical_signals_perfect_correlation(self):
        """Identical signals should give correlation = 1."""
        data = np.tile(np.sin(np.linspace(0, 10, 100)), (5, 1))
        raw = MockRaw(data)
        labels = [f"ch{i}" for i in range(5)]

        conn = compute_connectivity(raw, labels)

        # Off-diagonal should be ~1
        for i in range(5):
            for j in range(5):
                if i != j:
                    assert conn[i, j] > 0.99


class TestThresholdConnectivity:
    """Test threshold_connectivity function."""

    def test_threshold_zeros_weak(self):
        """Values below threshold should become zero."""
        conn = np.array(
            [
                [1.0, 0.5, 0.2],
                [0.5, 1.0, 0.8],
                [0.2, 0.8, 1.0],
            ]
        )
        result = threshold_connectivity(conn, threshold=0.4)

        assert result[0, 2] == 0.0  # 0.2 < 0.4
        assert result[2, 0] == 0.0
        assert result[0, 1] == 0.5  # 0.5 >= 0.4
        assert result[1, 2] == 0.8  # 0.8 >= 0.4

    def test_threshold_absolute(self):
        """Absolute threshold should zero out negative weak values."""
        conn = np.array(
            [
                [1.0, -0.5, 0.2],
                [-0.5, 1.0, -0.8],
                [0.2, -0.8, 1.0],
            ]
        )
        result = threshold_connectivity(conn, threshold=0.4, absolute=True)

        assert result[0, 1] == -0.5  # |-0.5| = 0.5 >= 0.4, so kept
        assert result[0, 1] == -0.5  # Actually kept because abs >= threshold
        assert result[0, 2] == 0.0  # |0.2| < 0.4

    def test_threshold_relative(self):
        """Relative threshold (absolute=False) keeps negative strong values."""
        conn = np.array(
            [
                [1.0, -0.5, 0.2],
                [-0.5, 1.0, -0.8],
                [0.2, -0.8, 1.0],
            ]
        )
        result = threshold_connectivity(conn, threshold=0.4, absolute=False)

        assert result[0, 1] == 0.0  # -0.5 < 0.4
        assert result[1, 2] == 0.0  # -0.8 < 0.4
        assert result[0, 2] == 0.0  # 0.2 < 0.4
