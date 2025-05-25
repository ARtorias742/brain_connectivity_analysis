import matplotlib.pyplot as plt
import seaborn as sns
import networkx as nx
import numpy as np

def plot_connectivity_matrix(conn_matrix, labels, output_file):
    """
    Plot connectivity matrix as a heatmap.
    """
    plt.figure(figsize=(10, 8))
    sns.heatmap(conn_matrix, xticklabels=labels, yticklabels=labels, cmap="coolwarm", center=0)
    plt.title("Functional Connectivity Matrix")
    plt.savefig(output_file)
    plt.close()

def plot_network(graph, output_file):
    """
    Plot the brain network graph.
    """
    plt.figure(figsize=(12, 10))
    pos = nx.spring_layout(graph)
    nx.draw(graph, pos, with_labels=True, labels=nx.get_node_attributes(graph, "label"),
            node_color="lightblue", edge_color="gray", node_size=500, font_size=8)
    plt.title("Brain Network")
    plt.savefig(output_file)
    plt.close()