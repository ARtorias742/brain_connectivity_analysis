import mne
import os

def preprocess_fmri(raw_file, output_file):
    """
    Preprocess fMRI data: load, filter, and apply ICA for artifact removal.
    """
    # Load raw data
    raw = mne.io.read_raw_fif(raw_file, preload=True)
    
    # Band-pass filter (0.01-0.1 Hz for fMRI)
    raw.filter(l_freq=0.01, h_freq=0.1)
    
    # Apply ICA for artifact removal
    ica = mne.preprocessing.ICA(n_components=20, random_state=42)
    ica.fit(raw)
    ica.apply(raw)
    
    # Save preprocessed data
    raw.save(output_file, overwrite=True)
    return raw