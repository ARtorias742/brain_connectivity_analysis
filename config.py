"""
config.py — Single validated configuration entry point.

Precedence: environment variables > config.yaml > defaults.
Uses pydantic-settings for validation and type coercion.
"""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class PathsConfig(BaseSettings):
    data_dir: Path = Field(default=Path("data/raw"), description="Raw data directory")
    processed_dir: Path = Field(default=Path("data/processed"), description="Preprocessed output directory")
    results_dir: Path = Field(default=Path("results"), description="Results output directory")
    labels_file: Path = Field(
        default=Path("data/labels/parcellation_labels.csv"), description="Parcellation labels CSV"
    )

    model_config = SettingsConfigDict(env_prefix="PATHS_", env_nested_delimiter="__")


class PipelineConfig(BaseSettings):
    connectivity_threshold: float = Field(default=0.3, ge=0.0, le=1.0, description="Graph edge threshold")
    filter_low_freq: float = Field(default=0.01, gt=0, description="Band-pass low frequency (Hz)")
    filter_high_freq: float = Field(default=0.1, gt=0, description="Band-pass high frequency (Hz)")
    ica_n_components: int = Field(default=20, gt=0, le=100, description="ICA components for artifact removal")
    random_seed: int = Field(default=42, ge=0, description="Random seed for reproducibility")

    @field_validator("filter_high_freq")
    @classmethod
    def _high_gt_low(cls, v: float, info) -> float:
        low = info.data.get("filter_low_freq")
        if low is not None and v <= low:
            raise ValueError("filter_high_freq must be greater than filter_low_freq")
        return v

    model_config = SettingsConfigDict(env_prefix="PIPELINE_", env_nested_delimiter="__")


class SubjectsConfig(BaseSettings):
    healthy: list[str] = Field(default_factory=lambda: ["hcp_fmri_subject1.fif", "hcp_fmri_subject2.fif"])
    diseased: list[str] = Field(default_factory=lambda: ["hcp_fmri_subject3.fif", "hcp_fmri_subject4.fif"])

    model_config = SettingsConfigDict(env_prefix="SUBJECTS_", env_nested_delimiter="__")


class TrackingConfig(BaseSettings):
    mlflow_uri: str = Field(default="", description="MLflow tracking URI")
    mlflow_experiment: str = Field(default="brain-connectivity", description="MLflow experiment name")
    wandb_project: str = Field(default="", description="W&B project name")
    wandb_entity: str = Field(default="", description="W&B entity/team")

    model_config = SettingsConfigDict(env_prefix="TRACKING_", env_nested_delimiter="__")


class OutputConfig(BaseSettings):
    save_connectivity_matrices: bool = True
    save_graphs: bool = True
    save_plots: bool = True
    plot_dpi: int = Field(default=150, ge=50, le=600)

    model_config = SettingsConfigDict(env_prefix="OUTPUT_", env_nested_delimiter="__")


class LoggingConfig(BaseSettings):
    level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    format: Literal["json", "text"] = "json"
    file: str = Field(default="", description="Log file path (empty = stdout)")

    model_config = SettingsConfigDict(env_prefix="LOGGING_", env_nested_delimiter="__")


class Settings(BaseSettings):
    paths: PathsConfig = Field(default_factory=PathsConfig)
    pipeline: PipelineConfig = Field(default_factory=PipelineConfig)
    subjects: SubjectsConfig = Field(default_factory=SubjectsConfig)
    tracking: TrackingConfig = Field(default_factory=TrackingConfig)
    output: OutputConfig = Field(default_factory=OutputConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)

    model_config = SettingsConfigDict(
        yaml_file="config.yaml",
        env_nested_delimiter="__",
        extra="ignore",
    )


# Global singleton (lazy-loaded)
_settings: Settings | None = None


def get_settings() -> Settings:
    """Get validated settings (loads on first call)."""
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings


def reset_settings() -> None:
    """Reset singleton (for testing)."""
    global _settings
    _settings = None


if __name__ == "__main__":
    # Quick validation test
    s = get_settings()
    print(f"Data dir: {s.paths.data_dir}")
    print(f"Threshold: {s.pipeline.connectivity_threshold}")
    print(f"Healthy subjects: {s.subjects.healthy}")
    print("Config validation: OK")
