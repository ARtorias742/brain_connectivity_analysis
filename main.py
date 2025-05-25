import os
import numpy as np
import mne
from scripts.preprocess import preprocess_fmri
from scripts.connectivity import compute_connectivity
from scripts.graph_analysis import build_graph, compute_metrics
from scripts.visualize import plot_connectivity_matrix, plot_network

# Define paths
data_dir = "data/raw"
processed_dir = "data/processed"
results_dir = "results"
os.makedirs(processed_dir, exist_ok=True)
os.makedirs(results_dir, exist_ok=True)

# Sample subject IDs (healthy and diseased groups)
healthy_subjects = ["hcp_fmri_subject1.fif", "hcp_fmri_subject2.fif"]
diseased_subjects = ["hcp_fmri_subject3.fif", "hcp_fmri_subject4.fif"]

# Parcellation labels (e.g., from HCP or atlas)
labels_file = "data/labels/parcellation_labels.csv"
labels = np.genfromtxt(labels_file, delimiter=',', dtype=str)

# Process subjects
all_metrics = {"healthy": [], "diseased": []}
for group, subjects in [("healthy", healthy_subjects), ("diseased", diseased_subjects)]:
    for subject in subjects:
        # Preprocess fMRI data
        raw_file = os.path.join(data_dir, subject)
        preprocessed_file = os.path.join(processed_dir, f"preprocessed_{subject}")
        preprocessed_data = preprocess_fmri(raw_file, preprocessed_file)
        
        # Compute connectivity matrix
        conn_matrix = compute_connectivity(preprocessed_data, labels)
        np.save(os.path.join(results_dir, f"connectivity_matrices/{subject}_conn.npy"), conn_matrix)
        
        # Build graph and compute metrics
        graph = build_graph(conn_matrix, labels)
        metrics = compute_metrics(graph)
        all_metrics[group].append(metrics)
        
        # Visualize
        plot_connectivity_matrix(conn_matrix, labels, os.path.join(results_dir, f"plots/{subject}_conn_matrix.png"))
        plot_network(graph, os.path.join(results_dir, f"plots/{subject}_network.png"))
    
    # Save group metrics
    np.save(os.path.join(results_dir, f"metrics/{group}_metrics.npy"), all_metrics[group])

print("Analysis complete. Results saved in", results_dir)