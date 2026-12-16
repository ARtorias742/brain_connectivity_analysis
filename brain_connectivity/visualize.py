"""
Visualization module for connectivity matrices and brain networks.
"""

import matplotlib

matplotlib.use("Agg")  # Non-interactive backend
from pathlib import Path

import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import seaborn as sns

from config import get_settings


def plot_connectivity_matrix(
    conn_matrix: np.ndarray,
    labels: list[str],
    output_file: str | Path,
    *,
    cmap: str = "coolwarm",
    center: float = 0.0,
    figsize: tuple[int, int] = (10, 8),
    dpi: int | None = None,
    title: str = "Functional Connectivity Matrix",
) -> None:
    """
    Plot connectivity matrix as a heatmap.

    Args:
        conn_matrix: Square connectivity matrix
        labels: Region labels
        output_file: Output path (PNG, PDF, SVG)
        cmap: Colormap name
        center: Center value for diverging colormap
        figsize: Figure size (width, height) in inches
        dpi: DPI for raster output. Defaults to config.
        title: Plot title
    """
    s = get_settings()
    dpi = dpi if dpi is not None else s.output.plot_dpi

    fig, ax = plt.subplots(figsize=figsize)
    sns.heatmap(
        conn_matrix,
        xticklabels=labels,
        yticklabels=labels,
        cmap=cmap,
        center=center,
        square=True,
        cbar_kws={"label": "Correlation"},
        ax=ax,
    )
    ax.set_title(title, fontsize=14, pad=20)
    plt.xticks(rotation=45, ha="right", fontsize=8)
    plt.yticks(rotation=0, fontsize=8)
    plt.tight_layout()
    plt.savefig(output_file, dpi=dpi, bbox_inches="tight")
    plt.close(fig)


def plot_network(
    graph: nx.Graph,
    output_file: str | Path,
    *,
    layout: str = "spring",
    figsize: tuple[int, int] = (12, 10),
    dpi: int | None = None,
    node_size: int = 500,
    font_size: int = 8,
    edge_alpha: float = 0.6,
    title: str = "Brain Network",
) -> None:
    """
    Plot the brain network graph.

    Args:
        graph: NetworkX Graph
        output_file: Output path
        layout: Layout algorithm ("spring", "kamada_kawai", "circular", "spectral")
        figsize: Figure size
        dpi: DPI. Defaults to config.
        node_size: Node size in points
        font_size: Label font size
        edge_alpha: Edge transparency
        title: Plot title
    """
    s = get_settings()
    dpi = dpi if dpi is not None else s.output.plot_dpi

    # Choose layout
    if layout == "spring":
        pos = nx.spring_layout(graph, weight="weight", seed=42)
    elif layout == "kamada_kawai":
        pos = nx.kamada_kawai_layout(graph, weight="weight")
    elif layout == "circular":
        pos = nx.circular_layout(graph)
    elif layout == "spectral":
        pos = nx.spectral_layout(graph, weight="weight")
    else:
        pos = nx.spring_layout(graph, weight="weight", seed=42)

    fig, ax = plt.subplots(figsize=figsize)

    # Draw edges with width proportional to weight
    edges = graph.edges(data=True)
    weights = [d.get("weight", 1.0) for _, _, d in edges]
    max_w = max(weights) if weights else 1.0
    edge_widths = [1.0 + 3.0 * (w / max_w) for w in weights]

    nx.draw_networkx_edges(
        graph,
        pos,
        ax=ax,
        width=edge_widths,
        alpha=edge_alpha,
        edge_color="gray",
    )

    # Draw nodes
    nx.draw_networkx_nodes(
        graph,
        pos,
        ax=ax,
        node_size=node_size,
        node_color="lightblue",
        edgecolors="navy",
        linewidths=1.0,
    )

    # Draw labels
    labels = nx.get_node_attributes(graph, "label")
    nx.draw_networkx_labels(
        graph,
        pos,
        labels=labels,
        ax=ax,
        font_size=font_size,
        font_weight="bold",
    )

    ax.set_title(title, fontsize=14, pad=20)
    ax.axis("off")
    plt.tight_layout()
    plt.savefig(output_file, dpi=dpi, bbox_inches="tight")
    plt.close(fig)


def plot_group_comparison(
    healthy_metrics: list[dict],
    diseased_metrics: list[dict],
    output_file: str | Path,
    *,
    metrics: list[str] = None,
    dpi: int | None = None,
) -> None:
    """
    Plot group comparison of graph metrics (healthy vs diseased).

    Args:
        healthy_metrics: List of metric dicts for healthy subjects
        diseased_metrics: List of metric dicts for diseased subjects
        output_file: Output path
        metrics: List of metric keys to plot. Defaults to common ones.
        dpi: DPI. Defaults to config.
    """
    s = get_settings()
    dpi = dpi if dpi is not None else s.output.plot_dpi

    if metrics is None:
        metrics = ["clustering", "global_efficiency", "local_efficiency", "modularity", "small_worldness"]

    fig, axes = plt.subplots(1, len(metrics), figsize=(5 * len(metrics), 5), squeeze=False)

    for idx, metric in enumerate(metrics):
        ax = axes[0, idx]
        h_vals = [m.get(metric, 0) for m in healthy_metrics if metric in m]
        d_vals = [m.get(metric, 0) for m in diseased_metrics if metric in m]

        if h_vals or d_vals:
            data = [h_vals, d_vals]
            ax.boxplot(data, labels=["Healthy", "Diseased"], showmeans=True)
            ax.set_ylabel(metric.replace("_", " ").title())
            ax.set_title(f"{metric.replace('_', ' ').title()} Comparison")

    fig.suptitle("Group Comparison: Healthy vs. Diseased", fontsize=16)
    plt.tight_layout()
    plt.savefig(output_file, dpi=dpi, bbox_inches="tight")
    plt.close(fig)


def plot_subject_metrics(
    metrics: dict,
    labels: list[str],
    output_file: str | Path,
    *,
    dpi: int | None = None,
) -> None:
    """
    Plot per-subject metric values.

    Args:
        metrics: Dict with keys 'healthy' and 'diseased' containing lists of metric dicts
        labels: Metric names to plot
        output_file: Output path
        dpi: DPI. Defaults to config.
    """
    s = get_settings()
    dpi = dpi if dpi is not None else s.output.plot_dpi

    fig, axes = plt.subplots(len(labels), 1, figsize=(10, 4 * len(labels)), squeeze=False)

    for idx, label in enumerate(labels):
        ax = axes[idx, 0]
        h_vals = [m.get(label, 0) for m in metrics.get("healthy", []) if label in m]
        d_vals = [m.get(label, 0) for m in metrics.get("diseased", []) if label in m]

        x_h = np.arange(len(h_vals))
        x_d = np.arange(len(d_vals)) + len(h_vals) + 0.5

        ax.bar(x_h, h_vals, color="steelblue", alpha=0.7, label="Healthy")
        ax.bar(x_d, d_vals, color="coral", alpha=0.7, label="Diseased")
        ax.set_ylabel(label.replace("_", " ").title())
        ax.set_title(f"{label.replace('_', ' ').title()} by Subject")
        ax.legend()

    plt.tight_layout()
    plt.savefig(output_file, dpi=dpi, bbox_inches="tight")
    plt.close(fig)
