"""
Preprocessing module for fMRI/EEG data.

Provides band-pass filtering and ICA-based artifact removal.
"""

import mne
from mne.io import BaseRaw

from config import get_settings


def preprocess_fmri(
    raw_file: str,
    output_file: str,
    *,
    l_freq: float | None = None,
    h_freq: float | None = None,
    ica_n_components: int | None = None,
    random_seed: int | None = None,
) -> BaseRaw:
    """
    Preprocess fMRI data: load, filter, and apply ICA for artifact removal.

    Args:
        raw_file: Path to input .fif file
        output_file: Path to save preprocessed .fif file
        l_freq: Low frequency for band-pass filter (Hz). Defaults to config.
        h_freq: High frequency for band-pass filter (Hz). Defaults to config.
        ica_n_components: Number of ICA components. Defaults to config.
        random_seed: Random seed for ICA. Defaults to config.

    Returns:
        Preprocessed MNE Raw object
    """
    s = get_settings()
    l_freq = l_freq if l_freq is not None else s.pipeline.filter_low_freq
    h_freq = h_freq if h_freq is not None else s.pipeline.filter_high_freq
    ica_n_components = ica_n_components if ica_n_components is not None else s.pipeline.ica_n_components
    random_seed = random_seed if random_seed is not None else s.pipeline.random_seed

    # Load raw data
    raw = mne.io.read_raw_fif(raw_file, preload=True)

    # Band-pass filter
    raw.filter(l_freq=l_freq, h_freq=h_freq)

    # Apply ICA for artifact removal
    ica = mne.preprocessing.ICA(
        n_components=ica_n_components,
        random_state=random_seed,
        max_iter="auto",
    )
    ica.fit(raw)
    ica.apply(raw)

    # Save preprocessed data
    raw.save(output_file, overwrite=True)
    return raw


def preprocess_eeg(
    raw_file: str,
    output_file: str,
    *,
    l_freq: float = 1.0,
    h_freq: float = 40.0,
    ica_n_components: int = 20,
    random_seed: int = 42,
) -> BaseRaw:
    """
    Preprocess EEG data with standard parameters.

    Args:
        raw_file: Path to input .fif/.set/.edf file
        output_file: Path to save preprocessed file
        l_freq: Low frequency (Hz)
        h_freq: High frequency (Hz)
        ica_n_components: ICA components
        random_seed: Random seed

    Returns:
        Preprocessed MNE Raw object
    """
    raw = mne.io.read_raw(raw_file, preload=True)
    raw.filter(l_freq=l_freq, h_freq=h_freq)
    ica = mne.preprocessing.ICA(n_components=ica_n_components, random_state=random_seed)
    ica.fit(raw)
    ica.apply(raw)
    raw.save(output_file, overwrite=True)
    return raw
