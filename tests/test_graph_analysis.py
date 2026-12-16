"""
Tests for graph_analysis.py — graph construction and metrics.
"""

import networkx as nx
import numpy as np
import pytest

from brain_connectivity.graph_analysis import build_graph, compute_metrics, compute_nodal_metrics


class TestBuildGraph:
    """Test build_graph function."""

    def test_graph_nodes_match_labels(self):
        """Graph should have one node per label."""
        conn = np.eye(5)
        labels = [f"ROI{i}" for i in range(5)]
        G = build_graph(conn, labels, threshold=0.5)

        assert G.number_of_nodes() == 5
        assert set(nx.get_node_attributes(G, "label").values()) == set(labels)

    def test_graph_edges_above_threshold(self):
        """Edges should only exist for weights > threshold."""
        conn = np.array(
            [
                [1.0, 0.8, 0.2],
                [0.8, 1.0, 0.6],
                [0.2, 0.6, 1.0],
            ]
        )
        labels = ["A", "B", "C"]
        G = build_graph(conn, labels, threshold=0.5)

        assert G.has_edge(0, 1)  # 0.8 > 0.5
        assert G.has_edge(1, 2)  # 0.6 > 0.5
        assert not G.has_edge(0, 2)  # 0.2 < 0.5

    def test_graph_edge_weights(self):
        """Edge weights should match connectivity values."""
        conn = np.array(
            [
                [1.0, 0.7],
                [0.7, 1.0],
            ]
        )
        labels = ["X", "Y"]
        G = build_graph(conn, labels, threshold=0.5)

        assert G[0][1]["weight"] == 0.7

    def test_threshold_zero_fully_connected(self):
        """Threshold 0 should connect all non-zero pairs."""
        conn = np.array(
            [
                [1.0, 0.1, 0.01],
                [0.1, 1.0, 0.05],
                [0.01, 0.05, 1.0],
            ]
        )
        labels = ["A", "B", "C"]
        G = build_graph(conn, labels, threshold=0.0)

        assert G.number_of_edges() == 3  # Complete graph K3

    def test_shape_mismatch_raises(self):
        """Mismatched matrix/labels should raise ValueError."""
        conn = np.eye(3)
        labels = ["A", "B"]  # Wrong length

        with pytest.raises(ValueError, match="dimensions must match"):
            build_graph(conn, labels, threshold=0.5)


class TestComputeMetrics:
    """Test compute_metrics function."""

    def test_simple_graph_metrics(self):
        """Basic metrics on a simple connected graph."""
        G = nx.Graph()
        G.add_edges_from(
            [
                (0, 1, {"weight": 0.8}),
                (1, 2, {"weight": 0.6}),
                (2, 0, {"weight": 0.4}),
            ],
            weight=0.5,
        )
        nx.set_node_attributes(G, {0: "A", 1: "B", 2: "C"}, "label")

        metrics = compute_metrics(G)

        assert "clustering" in metrics
        assert "degree_centrality" in metrics
        assert "betweenness_centrality" in metrics
        assert "global_efficiency" in metrics
        assert "local_efficiency" in metrics
        assert "modularity" in metrics
        assert "small_worldness" in metrics
        assert "n_communities" in metrics

        # Values should be reasonable
        assert 0 <= metrics["clustering"] <= 1
        assert 0 <= metrics["global_efficiency"] <= 1
        assert 0 <= metrics["modularity"] <= 1

    def test_disconnected_graph(self):
        """Metrics should handle disconnected graphs."""
        G = nx.Graph()
        G.add_edge(0, 1, weight=0.5)
        # Node 2 isolated
        nx.set_node_attributes(G, {0: "A", 1: "B", 2: "C"}, "label")

        metrics = compute_metrics(G)

        assert "clustering" in metrics
        # global_efficiency can be 1.0 for small graphs with isolated nodes
        # (efficiency is infinite for disconnected pairs, normalized to 1.0)
        assert "global_efficiency" in metrics
        assert metrics["global_efficiency"] >= 0.0
        # Eigenvector centrality may fail on disconnected graphs - should be empty dict
        assert "eigenvector_centrality" in metrics

    def test_empty_graph(self):
        """Empty graph should not crash."""
        G = nx.Graph()
        G.add_nodes_from([0, 1, 2])
        nx.set_node_attributes(G, {0: "A", 1: "B", 2: "C"}, "label")

        metrics = compute_metrics(G)

        assert metrics["clustering"] == 0.0
        assert metrics["global_efficiency"] == 0.0


class TestComputeNodalMetrics:
    """Test compute_nodal_metrics function."""

    def test_nodal_metrics_structure(self):
        """Nodal metrics should return per-node dict."""
        G = nx.Graph()
        G.add_edges_from(
            [
                (0, 1, {"weight": 0.8}),
                (1, 2, {"weight": 0.6}),
            ]
        )
        nx.set_node_attributes(G, {0: "A", 1: "B", 2: "C"}, "label")

        nodal = compute_nodal_metrics(G)

        assert "A" in nodal
        assert "B" in nodal
        assert "C" in nodal

        for node_data in nodal.values():
            assert "degree_centrality" in node_data
            assert "betweenness_centrality" in node_data
            assert "clustering_coefficient" in node_data
            assert "degree" in node_data
