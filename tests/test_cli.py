from __future__ import annotations

from pathlib import Path

from typer.testing import CliRunner

from timeline_maker import __version__
from timeline_maker.cli import app

FIXTURE = Path(__file__).parent / "fixtures" / "minimal.yaml"


def test_root_help_lists_commands() -> None:
    runner = CliRunner()
    result = runner.invoke(app, [])
    assert result.exit_code == 0
    out = result.stdout.lower()
    assert "timeline-maker" in out
    assert "generate" in out


def test_generate_help_english() -> None:
    runner = CliRunner()
    result = runner.invoke(app, ["generate", "--help"])
    assert result.exit_code == 0
    assert "Generate an .xlsx workbook" in result.stdout


def test_prompt_help_english() -> None:
    runner = CliRunner()
    result = runner.invoke(app, ["prompt", "--help"])
    assert result.exit_code == 0
    assert "English" in result.stdout or "LLM" in result.stdout


def test_version_flag() -> None:
    runner = CliRunner()
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert result.stdout.strip() == __version__


def test_generate_from_fixture(tmp_path: Path) -> None:
    runner = CliRunner()
    out = tmp_path / "t.xlsx"
    result = runner.invoke(app, ["generate", "--from", str(FIXTURE), "-o", str(out)])
    assert result.exit_code == 0, result.stdout + result.stderr
    assert out.is_file()
