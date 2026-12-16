#!/usr/bin/env python
"""Micro-benchmarks for brain_connectivity_analysis."""

import argparse
import json
import statistics
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def bench(fn, repeat, warmup=5):
    for _ in range(warmup):
        fn()
    times = []
    for _ in range(repeat):
        t0 = time.perf_counter()
        fn()
        times.append(time.perf_counter() - t0)
    ms = [t * 1000 for t in times]
    return {
        "mean_ms": round(statistics.mean(ms), 4),
        "median_ms": round(statistics.median(ms), 4),
        "p95_ms": round(sorted(ms)[max(0, int(len(ms) * 0.95) - 1)], 4),
        "ops_per_sec": round(1000 / statistics.mean(ms), 1) if statistics.mean(ms) else None,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repeat", type=int, default=200)
    ap.add_argument("--out")
    args = ap.parse_args()
    r = args.repeat
    out = {}

    # Create temp dir for benchmark files
    tmpdir = Path(tempfile.mkdtemp(prefix="bench_"))
    labels = [f"ROI{i}" for i in range(50)]
    labels_file = tmpdir / "labels.csv"
    labels_file.write_text(",".join(labels) + "\n")
    subj_file = tmpdir / "subjects.json"
    subj_file.write_text(json.dumps({"healthy": labels[:25], "diseased": labels[25:]}))

    # Import time
    t0 = time.perf_counter()
    from brain_connectivity.connectivity import compute_connectivity
    from brain_connectivity.graph_analysis import build_graph, compute_metrics
    from brain_connectivity.pipeline import load_labels, load_subjects
    from config import get_settings, reset_settings

    out["import_brain_connectivity_s"] = round(time.perf_counter() - t0, 4)

    # Config load
    def load_config():
        reset_settings()
        get_settings()

    out["config_load"] = bench(load_config, r)

    # Connectivity computation (synthetic)
    import numpy as np

    class MockRaw:
        def __init__(self, data):
            self._data = data
            self.info = {"sfreq": 100.0}

        def get_data(self):
            return self._data

    synth_data = np.random.default_rng(42).normal(size=(50, 1000))
    raw = MockRaw(synth_data)

    def compute_conn():
        compute_connectivity(raw, labels)

    out["connectivity_50x1000"] = bench(compute_conn, r)

    # Graph build
    conn_matrix = np.corrcoef(synth_data)

    def build_g():
        build_graph(conn_matrix, labels, threshold=0.3)

    out["graph_build_50"] = bench(build_g, r)

    # Graph metrics
    G = build_graph(conn_matrix, labels, threshold=0.3)

    def compute_m():
        compute_metrics(G)

    out["graph_metrics_50"] = bench(compute_m, r)

    # Label loading
    def load_l():
        load_labels(labels_file)

    out["load_labels_50"] = bench(load_l, r)

    # Subject loading
    def load_s():
        load_subjects(subj_file)

    out["load_subjects_50"] = bench(load_s, r)

    # Pipeline dry run (config only) - need to set up labels file
    def pipeline_dry():
        import os

        from brain_connectivity.pipeline import run_pipeline

        os.environ["PATHS__LABELS_FILE"] = str(labels_file)
        reset_settings()
        run_pipeline(dry_run=True)

    out["pipeline_dry_run"] = bench(pipeline_dry, min(r, 50))

    print(json.dumps(out, indent=2))
    if args.out:
        Path(args.out).write_text(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
