import numpy as np
from mne.connectivity import spectral_connectivity

def compute_connectivity(raw, labels):
    """
    Compute functional connectivity matrix using correlation.
    """
    # Extract time series for each region (assuming parcellated data)
    data = raw.get_data()  # Shape: (n_channels, n_times)
    
    # Compute correlation matrix as connectivity measure
    conn_matrix = np.corrcoef(data)
    
    # Ensure no NaN values
    conn_matrix = np.nan_to_num(conn_matrix, nan=0.0)
    
    return conn_matrix