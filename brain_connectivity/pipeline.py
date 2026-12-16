"""
Main analysis pipeline — orchestrates the full neuroimaging workflow.

This module provides the `run_pipeline` function that can be called
programmatically or via the CLI.
"""

import json
import os
from pathlib import Path
from typing import Any

import numpy as np
from loguru import logger

from brain_connectivity.connectivity import compute_connectivity
from brain_connectivity.graph_analysis import build_graph, compute_metrics, compute_nodal_metrics
from brain_connectivity.preprocess import preprocess_fmri
from brain_connectivity.visualize import (
    plot_connectivity_matrix,
    plot_group_comparison,
    plot_network,
    plot_subject_metrics,
)
from config import get_settings


def setup_logging() -> None:
    """Configure structured logging based on settings."""
    s = get_settings()
    logger.remove()
    if s.logging.format == "json":
        logger.add(
            s.logging.file or os.sys.stdout,
            format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {name}:{function}:{line} | {message}",
            level=s.logging.level,
            serialize=True,
        )
    else:
        logger.add(
            s.logging.file or os.sys.stdout,
            format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | <level>{message}</level>",
            level=s.logging.level,
        )


def load_labels(labels_file: str | Path) -> list[str]:
    """Load parcellation labels from CSV file."""
    labels = np.genfromtxt(labels_file, delimiter=",", dtype=str, encoding="utf-8")
    # Handle 0-d array (single label) and 1-d/2-d arrays
    if labels.ndim == 0:
        labels = np.array([labels])
    elif labels.ndim > 1:
        labels = labels.flatten()
    return [str(l).strip() for l in labels if str(l).strip()]


def load_subjects(subjects_file: str | Path) -> dict[str, list[str]]:
    """Load subject lists from JSON file."""
    with open(subjects_file) as f:
        data = json.load(f)
    return {
        "healthy": data.get("healthy", []),
        "diseased": data.get("diseased", []),
    }


def run_pipeline(
    *,
    subjects_file: str | Path | None = None,
    output_dir: str | Path | None = None,
    dry_run: bool = False,
) -> dict[str, Any]:
    """
    Run the full brain connectivity analysis pipeline.

    Args:
        subjects_file: JSON file with healthy/diseased subject lists.
                       If None, uses config.yaml subjects.
        output_dir: Override results directory. If None, uses config.
        dry_run: If True, only validate config and log steps without executing.

    Returns:
        Dictionary with pipeline results and output paths
    """
    s = get_settings()
    setup_logging()

    # Resolve paths
    data_dir = Path(s.paths.data_dir)
    processed_dir = Path(s.paths.processed_dir)
    results_dir = Path(output_dir) if output_dir else Path(s.paths.results_dir)
    labels_file = Path(s.paths.labels_file)

    # Create directories
    for d in [
        processed_dir,
        results_dir / "connectivity_matrices",
        results_dir / "plots",
        results_dir / "metrics",
        results_dir / "nodal_metrics",
    ]:
        d.mkdir(parents=True, exist_ok=True)

    # Load labels
    if not labels_file.exists():
        raise FileNotFoundError(f"Labels file not found: {labels_file}")
    labels = load_labels(labels_file)
    logger.info(f"Loaded {len(labels)} parcellation labels")

    # Load subjects
    if subjects_file:
        subjects = load_subjects(subjects_file)
    else:
        subjects = {
            "healthy": s.subjects.healthy,
            "diseased": s.subjects.diseased,
        }
    logger.info(f"Subjects: healthy={len(subjects['healthy'])}, diseased={len(subjects['diseased'])}")

    if dry_run:
        logger.info("DRY RUN: Configuration validated. Would process:")
        for group, subs in subjects.items():
            for sub in subs:
                logger.info(f"  {group}: {sub}")
        return {"dry_run": True, "subjects": subjects}

    all_metrics = {"healthy": [], "diseased": []}
    all_nodal = {"healthy": [], "diseased": []}

    for group, subject_list in subjects.items():
        for subject in subject_list:
            logger.info(f"Processing {group}/{subject}")

            # Paths
            raw_file = data_dir / subject
            if not raw_file.exists():
                logger.warning(f"Raw file not found, skipping: {raw_file}")
                continue

            preprocessed_file = processed_dir / f"preprocessed_{subject}"
            conn_matrix_file = results_dir / "connectivity_matrices" / f"{subject}_conn.npy"
            graph_file = results_dir / "metrics" / f"{subject}_graph.gpickle"
            metrics_file = results_dir / "metrics" / f"{subject}_metrics.json"
            nodal_file = results_dir / "nodal_metrics" / f"{subject}_nodal.json"
            conn_plot_file = results_dir / "plots" / f"{subject}_conn_matrix.png"
            net_plot_file = results_dir / "plots" / f"{subject}_network.png"

            # 1. Preprocess
            logger.debug(f"Preprocessing {raw_file}")
            preprocessed = preprocess_fmri(str(raw_file), str(preprocessed_file))

            # 2. Compute connectivity
            logger.debug("Computing connectivity matrix")
            conn_matrix = compute_connectivity(preprocessed, labels)
            np.save(conn_matrix_file, conn_matrix)

            # 3. Build graph
            logger.debug("Building graph")
            graph = build_graph(conn_matrix, labels)

            # 4. Compute metrics
            logger.debug("Computing graph metrics")
            metrics = compute_metrics(graph)
            nodal = compute_nodal_metrics(graph)

            # Save metrics
            with open(metrics_file, "w") as f:
                json.dump(metrics, f, indent=2, default=str)
            with open(nodal_file, "w") as f:
                json.dump(nodal, f, indent=2, default=str)

            all_metrics[group].append(metrics)
            all_nodal[group].append(nodal)

            # 5. Visualize
            if s.output.save_plots:
                logger.debug("Generating visualizations")
                plot_connectivity_matrix(conn_matrix, labels, conn_plot_file)
                plot_network(graph, net_plot_file)

            logger.success(f"Completed {group}/{subject}")

    # Save group-level metrics
    for group in ["healthy", "diseased"]:
        group_metrics_file = results_dir / "metrics" / f"{group}_metrics.npy"
        np.save(group_metrics_file, all_metrics[group])

    # Generate group comparison plots
    if s.output.save_plots and all_metrics["healthy"] and all_metrics["diseased"]:
        logger.info("Generating group comparison plots")
        plot_group_comparison(
            all_metrics["healthy"],
            all_metrics["diseased"],
            results_dir / "plots" / "group_comparison.png",
        )
        plot_subject_metrics(
            all_metrics,
            ["clustering", "global_efficiency", "modularity", "small_worldness"],
            results_dir / "plots" / "subject_metrics.png",
        )

    logger.success(f"Pipeline complete. Results in {results_dir}")

    return {
        "results_dir": str(results_dir),
        "subjects_processed": {g: len(m) for g, m in all_metrics.items()},
        "metrics": all_metrics,
        "nodal_metrics": all_nodal,
    }


if __name__ == "__main__":
    # Allow running as module: python -m brain_connectivity.pipeline
    run_pipeline()
