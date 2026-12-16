"""
Graph theory analysis module.

Builds networks from connectivity matrices and computes graph metrics.
"""

import networkx as nx
import numpy as np

from config import get_settings


def build_graph(
    conn_matrix: np.ndarray,
    labels: list[str],
    threshold: float | None = None,
) -> nx.Graph:
    """
    Build a graph from connectivity matrix, thresholding weak connections.

    Args:
        conn_matrix: Square connectivity matrix (n_regions x n_regions)
        labels: Region labels (length n_regions)
        threshold: Edge weight threshold. Defaults to config.

    Returns:
        NetworkX Graph with nodes labeled and weighted edges
    """
    s = get_settings()
    threshold = threshold if threshold is not None else s.pipeline.connectivity_threshold

    if conn_matrix.shape[0] != len(labels) or conn_matrix.shape[1] != len(labels):
        raise ValueError("Connectivity matrix dimensions must match labels length")

    G = nx.Graph()

    # Add nodes with labels
    for i, label in enumerate(labels):
        G.add_node(i, label=label, name=label)

    # Add edges based on connectivity strength
    n_nodes = len(labels)
    for i in range(n_nodes):
        for j in range(i + 1, n_nodes):
            weight = conn_matrix[i, j]
            if abs(weight) > threshold:
                G.add_edge(i, j, weight=float(weight))

    return G


def compute_metrics(graph: nx.Graph) -> dict:
    """
    Compute graph theory metrics for a brain network.

    Args:
        graph: NetworkX Graph with weighted edges

    Returns:
        Dictionary of metrics:
        - clustering: average clustering coefficient
        - degree_centrality: dict node->centrality
        - betweenness_centrality: dict node->centrality
        - eigenvector_centrality: dict node->centrality (if computable)
        - global_efficiency: float
        - local_efficiency: float
        - modularity: float (using Louvain if available)
        - small_worldness: float (sigma)
    """
    metrics: dict = {}

    # Basic metrics
    metrics["clustering"] = nx.average_clustering(graph, weight="weight")
    metrics["degree_centrality"] = nx.degree_centrality(graph)
    metrics["betweenness_centrality"] = nx.betweenness_centrality(graph, weight="weight")

    # Eigenvector centrality (may not converge for disconnected/sparse graphs)
    try:
        metrics["eigenvector_centrality"] = nx.eigenvector_centrality_numpy(graph, weight="weight", max_iter=1000)
    except (nx.NetworkXError, np.linalg.LinAlgError, ValueError, RuntimeError, ArithmeticError, TypeError):
        metrics["eigenvector_centrality"] = {}

    # Efficiency metrics
    metrics["global_efficiency"] = nx.global_efficiency(graph)
    metrics["local_efficiency"] = nx.local_efficiency(graph)

    # Small-worldness (requires random reference graph)
    try:
        metrics["small_worldness"] = nx.sigma(graph, niter=10, nrand=5)
    except (nx.NetworkXError, ZeroDivisionError):
        metrics["small_worldness"] = 0.0

    # Modularity (using greedy modularity communities)
    try:
        from networkx.algorithms.community import greedy_modularity_communities

        communities = list(greedy_modularity_communities(graph, weight="weight"))
        metrics["modularity"] = nx.algorithms.community.modularity(graph, communities, weight="weight")
        metrics["n_communities"] = len(communities)
    except Exception:
        metrics["modularity"] = 0.0
        metrics["n_communities"] = 0

    return metrics


def compute_nodal_metrics(graph: nx.Graph) -> dict[str, dict]:
    """
    Compute per-node metrics for detailed analysis.

    Args:
        graph: NetworkX Graph

    Returns:
        Dict of node->metric dict
    """
    nodal = {}
    deg_cent = nx.degree_centrality(graph)
    bet_cent = nx.betweenness_centrality(graph, weight="weight")
    clust = nx.clustering(graph, weight="weight")

    for node in graph.nodes():
        nodal[graph.nodes[node].get("label", str(node))] = {
            "degree_centrality": deg_cent.get(node, 0.0),
            "betweenness_centrality": bet_cent.get(node, 0.0),
            "clustering_coefficient": clust.get(node, 0.0),
            "degree": graph.degree(node, weight="weight"),
        }

    return nodal
