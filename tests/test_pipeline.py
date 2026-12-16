"""
Tests for pipeline.py — main analysis pipeline orchestration.
"""

import json

from pathlib import Path
from unittest.mock import MagicMock, patch

import numpy as np
import pytest

from brain_connectivity.pipeline import run_pipeline, load_labels, load_subjects


class TestLoadLabels:
    """Test load_labels function."""

    def test_load_csv_labels(self, tmp_path):
        """Should load labels from CSV file."""
        labels_file = tmp_path / "labels.csv"
        labels_file.write_text("ROI1,ROI2,ROI3\n")

        labels = load_labels(labels_file)

        assert labels == ["ROI1", "ROI2", "ROI3"]

    def test_load_multiline_csv(self, tmp_path):
        """Should handle multi-line CSV."""
        labels_file = tmp_path / "labels.csv"
        labels_file.write_text("ROI1,ROI2\nROI3,ROI4\n")

        labels = load_labels(labels_file)

        assert labels == ["ROI1", "ROI2", "ROI3", "ROI4"]

    def test_missing_file_raises(self):
        """Missing file should raise FileNotFoundError."""
        with pytest.raises(FileNotFoundError):
            load_labels("/nonexistent/labels.csv")


class TestLoadSubjects:
    """Test load_subjects function."""

    def test_load_json_subjects(self, tmp_path):
        """Should load healthy/diseased from JSON."""
        subj_file = tmp_path / "subjects.json"
        subj_file.write_text(json.dumps({
            "healthy": ["h1.fif", "h2.fif"],
            "diseased": ["d1.fif"],
        }))

        subjects = load_subjects(subj_file)

        assert subjects["healthy"] == ["h1.fif", "h2.fif"]
        assert subjects["diseased"] == ["d1.fif"]

    def test_missing_keys_default_empty(self, tmp_path):
        """Missing keys should default to empty lists."""
        subj_file = tmp_path / "subjects.json"
        subj_file.write_text(json.dumps({}))

        subjects = load_subjects(subj_file)

        assert subjects["healthy"] == []
        assert subjects["diseased"] == []


class TestRunPipeline:
    """Test run_pipeline function (mocked)."""

    def test_dry_run_returns_early(self, monkeypatch, tmp_path):
        """Dry run should not process data."""
        from config import reset_settings

        # Create dummy subjects file
        subjects_file = tmp_path / "subjects.json"
        subjects_file.write_text('{"healthy": ["a.fif"], "diseased": ["b.fif"]}')

        # Create labels file and set env var BEFORE reset_settings
        labels_dir = tmp_path / "data" / "labels"
        labels_dir.mkdir(parents=True)
        labels_file = labels_dir / "parcellation_labels.csv"
        labels_file.write_text("ROI1,ROI2\n")
        monkeypatch.setenv("PATHS__LABELS_FILE", str(labels_file))

        reset_settings()

        result = run_pipeline(subjects_file=str(subjects_file), dry_run=True)

        assert result["dry_run"] is True
        assert "subjects" in result

    def test_pipeline_calls_steps(self, monkeypatch, tmp_path):
        """Pipeline should call all processing steps in order."""
        from config import reset_settings

        mocks = {}
        patchers = []

        for name, mock in [
            ("preprocess_fmri", MagicMock()),
            ("compute_connectivity", MagicMock(return_value=np.eye(2))),
            ("build_graph", MagicMock()),
            ("compute_metrics", MagicMock(return_value={"clustering": 0.5})),
            ("compute_nodal_metrics", MagicMock(return_value={"ROI1": {}})),
            ("plot_connectivity_matrix", MagicMock()),
            ("plot_network", MagicMock()),
            ("plot_group_comparison", MagicMock()),
            ("plot_subject_metrics", MagicMock()),
            ("load_labels", MagicMock(return_value=["ROI1", "ROI2"])),
        ]:
            patcher = patch(f"brain_connectivity.pipeline.{name}", mock)
            patchers.append(patcher)
            patcher.start()
            mocks[name] = mock

        try:
            from config import reset_settings

            # Create dummy data files
            data_dir = Path("data") / "raw"
            data_dir.mkdir(parents=True, exist_ok=True)
            (data_dir / "sub1.fif").write_bytes(b"dummy")

            # Create labels file and set env var BEFORE reset_settings
            labels_dir = tmp_path / "data" / "labels"
            labels_dir.mkdir(parents=True)
            labels_file = labels_dir / "parcellation_labels.csv"
            labels_file.write_text("ROI1,ROI2\n")
            monkeypatch.setenv("PATHS__LABELS_FILE", str(labels_file))

            reset_settings()

            # Create subjects file
            subjects_file = tmp_path / "subjects.json"
            subjects_file.write_text('{"healthy": ["sub1.fif"], "diseased": []}')

            # Run
            result = run_pipeline(
                subjects_file=str(tmp_path / "subjects.json"),
                output_dir=str(tmp_path / "results"),
            )

            # Verify calls
            assert mocks["preprocess_fmri"].called
            assert mocks["compute_connectivity"].called
            assert mocks["build_graph"].called
            assert mocks["compute_metrics"].called
            assert result["subjects_processed"]["healthy"] >= 0
        finally:
            for patcher in patchers:
                patcher.stop()

    def test_pipeline_creates_output_dirs(self, monkeypatch, tmp_path):
        """Pipeline should create output directories."""
        from config import reset_settings

        # Create subjects file
        subjects_file = tmp_path / "subjects.json"
        subjects_file.write_text('{"healthy": ["sub1.fif"], "diseased": []}')

        # Create labels file and set env var BEFORE reset_settings
        labels_dir = tmp_path / "data" / "labels"
        labels_dir.mkdir(parents=True)
        labels_file = labels_dir / "parcellation_labels.csv"
        labels_file.write_text("ROI1\n")
        monkeypatch.setenv("PATHS__LABELS_FILE", str(labels_file))

        reset_settings()

        # Create data file
        data_dir = Path("data") / "raw"
        data_dir.mkdir(parents=True, exist_ok=True)
        (data_dir / "sub1.fif").write_bytes(b"dummy")

        with (
            patch("brain_connectivity.pipeline.preprocess_fmri"),
            patch("brain_connectivity.pipeline.compute_connectivity", return_value=np.eye(1)),
            patch("brain_connectivity.pipeline.build_graph"),
            patch("brain_connectivity.pipeline.compute_metrics", return_value={}),
            patch("brain_connectivity.pipeline.compute_nodal_metrics", return_value={}),
        ):
            run_pipeline(
                subjects_file=str(subjects_file),
                output_dir=str(tmp_path / "results"),
                dry_run=False,
            )

        # Check dirs created
        assert (tmp_path / "results" / "connectivity_matrices").exists()
        assert (tmp_path / "results" / "plots").exists()
        assert (tmp_path / "results" / "metrics").exists()
        assert (tmp_path / "results" / "nodal_metrics").exists()
