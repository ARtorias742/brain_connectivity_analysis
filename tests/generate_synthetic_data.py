import click
from loguru import logger
#!/usr/bin/env python
"""
Generate synthetic fMRI data for smoke testing.

Creates:
- tests/synthetic_data/raw/*.fif (dummy MNE Raw files)
- tests/synthetic_data/labels/parcellation_labels.csv
- tests/synthetic_subjects.json

Run: python tests/generate_synthetic_data.py
"""

import json
from pathlib import Path

import numpy as np

try:
    import mne

    MNE_AVAILABLE = True
except ImportError:
    MNE_AVAILABLE = False


def generate_synthetic_fif(output_path: Path, n_channels: int = 10, n_times: int = 1000, sfreq: float = 100.0):
    """Generate a synthetic .fif file with random data."""
    if not MNE_AVAILABLE:
        # Create empty file as placeholder
        output_path.write_bytes(b"DUMMY_FIF")
        return

    rng = np.random.default_rng(42)
    data = rng.normal(size=(n_channels, n_times))
    # Add some correlation structure
    for i in range(1, n_channels):
        data[i] = 0.3 * data[0] + 0.7 * data[i]

    info = mne.create_info(ch_names=[f"ROI{i}" for i in range(n_channels)], sfreq=sfreq, ch_types="mag")
    raw = mne.io.RawArray(data, info)
    raw.save(output_path, overwrite=True)


def main():
    base = Path("tests/synthetic_data")
    raw_dir = base / "raw"
    labels_dir = base / "labels"
    processed_dir = base / "processed"
    results_dir = base / "results"

    for d in [raw_dir, labels_dir, processed_dir, results_dir]:
        d.mkdir(parents=True, exist_ok=True)

    n_subjects = 4
    n_channels = 10

    # Generate subject files
    healthy = []
    diseased = []

    for i in range(n_subjects):
        fname = f"synthetic_subject{i+1}.fif"
        generate_synthetic_fif(raw_dir / fname, n_channels=n_channels)
        if i < 2:
            healthy.append(fname)
        else:
            diseased.append(fname)

    # Generate labels file
    labels = [f"ROI{i}" for i in range(n_channels)]
    labels_file = labels_dir / "parcellation_labels.csv"
    np.savetxt(labels_file, [labels], delimiter=",", fmt="%s")

    # Generate subjects JSON
    subjects = {"healthy": healthy, "diseased": diseased}
    subjects_file = base / "synthetic_subjects.json"
    with open(subjects_file, "w") as f:
        json.dump(subjects, f, indent=2)

    logger.info(f"Generated synthetic data in {base}")
    click.echo(f"  Raw files: {len(list(raw_dir.glob('*.fif')))}")
    click.echo(f"  Labels: {labels_file}")
    click.echo(f"  Subjects: {subjects_file}")
    click.echo(f"  Healthy: {healthy}")
    click.echo(f"  Diseased: {diseased}")


if __name__ == "__main__":
    main()
