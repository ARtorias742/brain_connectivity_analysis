"""
Tests for config.py — validated configuration loading.
"""

from pathlib import Path

import pytest

from config import get_settings, reset_settings


class TestConfigValidation:
    """Test pydantic-settings validation."""

    def test_default_config_loads(self, monkeypatch):
        """Default config.yaml should load without errors."""
        monkeypatch.chdir("/home/ubuntu/repos/brain_connectivity_analysis")
        reset_settings()
        s = get_settings()
        assert s.paths.data_dir == Path("data/raw")
        assert s.pipeline.connectivity_threshold == 0.3
        assert s.pipeline.random_seed == 42

    def test_env_override_paths(self, monkeypatch):
        """Environment variables should override config.yaml."""
        monkeypatch.setenv("PATHS__DATA_DIR", "/custom/data")
        monkeypatch.setenv("PATHS__RESULTS_DIR", "/custom/results")
        reset_settings()
        s = get_settings()
        assert s.paths.data_dir == Path("/custom/data")
        assert s.paths.results_dir == Path("/custom/results")

    def test_env_override_pipeline(self, monkeypatch):
        """Environment variables should override pipeline config."""
        monkeypatch.setenv("PIPELINE__CONNECTIVITY_THRESHOLD", "0.5")
        monkeypatch.setenv("PIPELINE__RANDOM_SEED", "123")
        reset_settings()
        s = get_settings()
        assert s.pipeline.connectivity_threshold == 0.5
        assert s.pipeline.random_seed == 123

    def test_threshold_validation(self, monkeypatch):
        """Threshold must be in [0, 1]."""
        monkeypatch.setenv("PIPELINE__CONNECTIVITY_THRESHOLD", "1.5")
        reset_settings()
        with pytest.raises(ValueError):  # ValidationError
            get_settings()

    def test_filter_validation(self, monkeypatch):
        """High freq must be > low freq."""
        monkeypatch.setenv("PIPELINE__FILTER_LOW_FREQ", "0.1")
        monkeypatch.setenv("PIPELINE__FILTER_HIGH_FREQ", "0.05")
        reset_settings()
        with pytest.raises(ValueError):
            get_settings()

    def test_positive_validation(self, monkeypatch):
        """Frequencies and components must be positive."""
        monkeypatch.setenv("PIPELINE__FILTER_LOW_FREQ", "-1")
        reset_settings()
        with pytest.raises(ValueError):
            get_settings()

        monkeypatch.setenv("PIPELINE__FILTER_LOW_FREQ", "0.01")
        monkeypatch.setenv("PIPELINE__ICA_N_COMPONENTS", "0")
        reset_settings()
        with pytest.raises(ValueError):
            get_settings()

    def test_yaml_file_missing_ok(self, monkeypatch, tmp_path):
        """Missing config.yaml should use defaults (not fail)."""
        monkeypatch.chdir(tmp_path)
        reset_settings()
        s = get_settings()
        assert s.paths.data_dir == Path("data/raw")  # default


class TestSettingsModel:
    """Test Settings model directly."""

    def test_paths_config(self):
        """PathsConfig validates Path types."""
        from config import PathsConfig

        pc = PathsConfig(data_dir="/tmp/data")
        assert pc.data_dir == Path("/tmp/data")

    def test_pipeline_config(self):
        """PipelineConfig validates ranges."""
        from config import PipelineConfig

        pc = PipelineConfig(connectivity_threshold=0.5, random_seed=99)
        assert pc.connectivity_threshold == 0.5
        assert pc.random_seed == 99

    def test_subjects_config(self):
        """SubjectsConfig accepts lists."""
        from config import SubjectsConfig

        sc = SubjectsConfig(healthy=["a.fif"], diseased=["b.fif"])
        assert sc.healthy == ["a.fif"]
        assert sc.diseased == ["b.fif"]


def test_reset_settings(monkeypatch):
    """reset_settings clears singleton."""
    monkeypatch.chdir("/home/ubuntu/repos/brain_connectivity_analysis")
    reset_settings()
    s1 = get_settings()
    reset_settings()
    s2 = get_settings()
    assert s1 is not s2  # new instance
