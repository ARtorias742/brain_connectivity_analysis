"""
Tests for cli.py — command-line interface.
"""

import json
import tempfile
from pathlib import Path
from unittest.mock import patch

from click.testing import CliRunner

from brain_connectivity.cli import cli


class TestCLI:
    """Test CLI commands."""

    def test_help(self):
        """Help should work."""
        runner = CliRunner()
        result = runner.invoke(cli, ["--help"])
        assert result.exit_code == 0
        assert "Brain Connectivity Analysis" in result.output

    def test_validate_config(self):
        """validate-config should show config."""
        runner = CliRunner()
        result = runner.invoke(cli, ["validate-config"])
        assert result.exit_code == 0
        assert "Configuration validated" in result.output
        assert "Data dir:" in result.output

    def test_generate_subjects_template(self):
        """generate-subjects-template should create file."""
        runner = CliRunner()
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "template.json"
            result = runner.invoke(cli, ["generate-subjects-template", "-o", str(output)])
            assert result.exit_code == 0
            assert output.exists()
            data = json.loads(output.read_text())
            assert "healthy" in data
            assert "diseased" in data

    @patch("brain_connectivity.cli.run_pipeline")
    def test_run_dry_run(self, mock_run_pipeline):
        """run --dry-run should call pipeline with dry_run=True."""
        runner = CliRunner()
        result = runner.invoke(cli, ["run", "--dry-run"])
        assert result.exit_code == 0
        mock_run_pipeline.assert_called_once()
        assert mock_run_pipeline.call_args.kwargs["dry_run"] is True

    @patch("brain_connectivity.cli.run_pipeline")
    def test_run_with_subjects_file(self, mock_run_pipeline, tmp_path):
        """run --subjects-file should pass file to pipeline."""
        subj_file = tmp_path / "subs.json"
        subj_file.write_text(json.dumps({"healthy": ["a.fif"], "diseased": ["b.fif"]}))

        runner = CliRunner()
        result = runner.invoke(cli, ["run", "--subjects-file", str(subj_file), "--dry-run"])
        assert result.exit_code == 0
        mock_run_pipeline.assert_called_once()
        assert mock_run_pipeline.call_args.kwargs["subjects_file"] == subj_file

    @patch("brain_connectivity.cli.run_pipeline")
    def test_run_with_output_dir(self, mock_run_pipeline, tmp_path):
        """run --output-dir should pass dir to pipeline."""
        out_dir = tmp_path / "out"
        runner = CliRunner()
        result = runner.invoke(cli, ["run", "--output-dir", str(out_dir), "--dry-run"])
        assert result.exit_code == 0
        mock_run_pipeline.assert_called_once()
        assert mock_run_pipeline.call_args.kwargs["output_dir"] == out_dir

    def test_check_data(self):
        """check-data should show data status."""
        runner = CliRunner()
        result = runner.invoke(cli, ["check-data"])
        assert result.exit_code == 0
        assert "Data directory:" in result.output
        assert "Labels file:" in result.output
