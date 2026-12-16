"""
Brain Connectivity Analysis — fMRI/EEG graph theory pipeline.

Analyze functional connectivity in neuroimaging data to study brain network
properties in healthy vs. diseased states.
"""

__version__ = "0.1.0"
__author__ = "ARtorias742"
__license__ = "GPL-3.0-or-later"

from brain_connectivity.pipeline import run_pipeline
from config import get_settings, reset_settings

__all__ = [
    "get_settings",
    "reset_settings",
    "run_pipeline",
]
