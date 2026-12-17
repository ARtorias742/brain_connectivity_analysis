#!/usr/bin/env python
"""Reproducible micro-benchmarks (no network, no API keys needed).

Usage (from brain_connectivity_analysis/):
    python benchmarks/bench.py [--repeat N] [--out results.json]

Measures: import time, config load, connectivity computation, graph operations.
"""

import argparse
import json
import statistics
import sys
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

    # Import time
    t0 = time.perf_counter()
    import brain_connectivity
    from brain_connectivity.config import get_settings, reset_settings
    from brain_connectivity.connectivity import compute_connectivity
    from brain_connectivity.graph_analysis import build_graph, compute_metrics
    from brain_connectivity.pipeline import load_labels, load_subjects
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
    labels = [f"ROI{i}" for i in range(50)]
    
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
    tmp = Path("/tmp/bench_labels.csv")
    tmp.write_text(",".join(labels) + "\n")
    def load_l():
        load_labels(tmp)
    out["load_labels_50"] = bench(load_l, r)

    # Subject loading
    subj_file = Path("/tmp/bench_subjects.json")
    subj_file.write_text(json.dumps({"healthy": labels[:25], "diseased": labels[25:]}))
    def load_s():
        load_subjects(subj_file)
    out["load_subjects_50"] = bench(load_s, r)

    # Pipeline dry run (config only)
    def pipeline_dry():
        from brain_connectivity.pipeline import run_pipeline
        run_pipeline(dry_run=True)
    out["pipeline_dry_run"] = bench(pipeline_dry, min(r, 50))

    print(json.dumps(out, indent=2))
    if args.out:
        Path(args.out).write_text(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()