"""
Command-line interface for Brain Connectivity Analysis.

Usage:
    brain-connectivity run [OPTIONS]
    brain-connectivity validate-config
    brain-connectivity generate-subjects-template
"""

import json
import sys
from pathlib import Path

import click
from loguru import logger

from brain_connectivity.pipeline import run_pipeline, setup_logging
from config import get_settings, reset_settings


@click.group()
@click.version_option(version="0.1.0", prog_name="brain-connectivity")
@click.option("--verbose", "-v", is_flag=True, help="Enable debug logging")
def cli(verbose: bool) -> None:
    """Brain Connectivity Analysis — fMRI/EEG graph theory pipeline."""
    if verbose:
        logger.remove()
        logger.add(sys.stderr, level="DEBUG")


@cli.command()
@click.option(
    "--subjects-file",
    "-s",
    type=click.Path(exists=True, path_type=Path),
    help="JSON file with healthy/diseased subject lists",
)
@click.option(
    "--output-dir",
    "-o",
    type=click.Path(path_type=Path),
    help="Override results directory",
)
@click.option(
    "--dry-run",
    is_flag=True,
    help="Validate config and show what would be processed without running",
)
def run(subjects_file: Path | None, output_dir: Path | None, dry_run: bool) -> None:
    """Run the full analysis pipeline."""
    setup_logging()
    try:
        result = run_pipeline(
            subjects_file=subjects_file,
            output_dir=output_dir,
            dry_run=dry_run,
        )
        if dry_run:
            click.echo("Dry run complete. No data processed.")
        else:
            click.echo(f"Pipeline complete. Results in: {result['results_dir']}")
            for group, count in result["subjects_processed"].items():
                click.echo(f"  {group}: {count} subjects processed")
    except Exception as e:
        logger.exception("Pipeline failed")
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command()
def validate_config() -> None:
    """Validate configuration and show resolved values."""
    reset_settings()  # Force reload
    s = get_settings()
    click.echo("Configuration validated successfully!")
    click.echo(f"Data dir: {s.paths.data_dir}")
    click.echo(f"Processed dir: {s.paths.processed_dir}")
    click.echo(f"Results dir: {s.paths.results_dir}")
    click.echo(f"Labels file: {s.paths.labels_file}")
    click.echo(f"Connectivity threshold: {s.pipeline.connectivity_threshold}")
    click.echo(f"Filter: {s.pipeline.filter_low_freq}-{s.pipeline.filter_high_freq} Hz")
    click.echo(f"ICA components: {s.pipeline.ica_n_components}")
    click.echo(f"Random seed: {s.pipeline.random_seed}")
    click.echo(f"Healthy subjects: {len(s.subjects.healthy)}")
    click.echo(f"Diseased subjects: {len(s.subjects.diseased)}")


@cli.command()
@click.option(
    "--output",
    "-o",
    type=click.Path(path_type=Path),
    default=Path("subjects_template.json"),
    help="Output file for template",
)
def generate_subjects_template(output: Path) -> None:
    """Generate a template JSON file for subject lists."""
    template = {
        "healthy": [
            "subject_001.fif",
            "subject_002.fif",
        ],
        "diseased": [
            "subject_003.fif",
            "subject_004.fif",
        ],
    }
    with open(output, "w") as f:
        json.dump(template, f, indent=2)
    click.echo(f"Template written to {output}")
    click.echo("Edit this file and pass with --subjects-file")


@cli.command()
def check_data() -> None:
    """Check if required data files exist."""
    s = get_settings()
    data_dir = Path(s.paths.data_dir)
    labels_file = Path(s.paths.labels_file)

    click.echo(f"Data directory: {data_dir} {'✓' if data_dir.exists() else '✗ MISSING'}")
    click.echo(f"Labels file: {labels_file} {'✓' if labels_file.exists() else '✗ MISSING'}")

    if data_dir.exists():
        fif_files = list(data_dir.glob("*.fif"))
        click.echo(f"Found {len(fif_files)} .fif files in {data_dir}")
        for f in fif_files[:10]:
            click.echo(f"  {f.name}")
        if len(fif_files) > 10:
            click.echo(f"  ... and {len(fif_files) - 10} more")


if __name__ == "__main__":
    cli()
