"""
Connectivity computation module.

Computes functional connectivity matrices from preprocessed neuroimaging data.
"""

import numpy as np
from mne.io import BaseRaw

from config import get_settings


def compute_connectivity(
    raw: BaseRaw,
    labels: list[str],
    method: str = "correlation",
) -> np.ndarray:
    """
    Compute functional connectivity matrix from preprocessed data.

    Args:
        raw: Preprocessed MNE Raw object
        labels: List of region/channel labels (length must match n_channels)
        method: Connectivity method ("correlation", "coherence", "plv")

    Returns:
        Connectivity matrix of shape (n_regions, n_regions)

    Raises:
        ValueError: If labels length doesn't match data channels
    """
    data = raw.get_data()  # Shape: (n_channels, n_times)

    if len(labels) != data.shape[0]:
        raise ValueError(f"Number of labels ({len(labels)}) must match number of channels ({data.shape[0]})")

    if method == "correlation":
        conn_matrix = np.corrcoef(data)
    elif method == "coherence":
        # Placeholder for spectral coherence
        from scipy.signal import coherence

        n_ch = data.shape[0]
        conn_matrix = np.eye(n_ch)
        for i in range(n_ch):
            for j in range(i + 1, n_ch):
                f, c = coherence(data[i], data[j], fs=raw.info["sfreq"])
                conn_matrix[i, j] = conn_matrix[j, i] = np.mean(c)
    elif method == "plv":
        # Phase Locking Value placeholder
        from scipy.signal import hilbert

        analytic = hilbert(data)
        phase = np.angle(analytic)
        n_ch = data.shape[0]
        conn_matrix = np.eye(n_ch)
        for i in range(n_ch):
            for j in range(i + 1, n_ch):
                plv = np.abs(np.mean(np.exp(1j * (phase[i] - phase[j]))))
                conn_matrix[i, j] = conn_matrix[j, i] = plv
    else:
        raise ValueError(f"Unknown method: {method}. Choose: correlation, coherence, plv")

    # Ensure no NaN values
    conn_matrix = np.nan_to_num(conn_matrix, nan=0.0, posinf=1.0, neginf=-1.0)

    return conn_matrix


def threshold_connectivity(
    conn_matrix: np.ndarray,
    threshold: float | None = None,
    *,
    absolute: bool = True,
) -> np.ndarray:
    """
    Apply threshold to connectivity matrix (zero out weak connections).

    Args:
        conn_matrix: Square connectivity matrix
        threshold: Threshold value (0-1 for correlation). Defaults to config.
        absolute: If True, threshold on absolute value

    Returns:
        Thresholded connectivity matrix
    """
    s = get_settings()
    threshold = threshold if threshold is not None else s.pipeline.connectivity_threshold

    if absolute:
        mask = np.abs(conn_matrix) > threshold
    else:
        mask = conn_matrix > threshold

    return conn_matrix * mask
