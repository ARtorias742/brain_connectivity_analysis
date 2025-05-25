import networkx as nx
import numpy as np

def build_graph(conn_matrix, labels, threshold=0.3):
    """
    Build a graph from connectivity matrix, thresholding weak connections.
    """
    G = nx.Graph()
    
    # Add nodes
    for i, label in enumerate(labels):
        G.add_node(i, label=label)
    
    # Add edges based on connectivity strength
    n_nodes = len(labels)
    for i in range(n_nodes):
        for j in range(i + 1, n_nodes):
            if abs(conn_matrix[i, j]) > threshold:
                G.add_edge(i, j, weight=conn_matrix[i, j])
    
    return G

def compute_metrics(graph):
    """
    Compute graph theory metrics: clustering coefficient, degree centrality, betweenness centrality.
    """
    metrics = {
        "clustering": nx.average_clustering(graph, weight="weight"),
        "degree_centrality": nx.degree_centrality(graph),
        "betweenness_centrality": nx.betweenness_centrality(graph, weight="weight")
    }
    return metrics