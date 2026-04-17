from __future__ import annotations

from pathlib import Path
from typing import Literal, cast

import typer
from rich.console import Console
from rich.syntax import Syntax

from timeline_maker import __version__
from timeline_maker.io_yaml import Format, dump_spec_to_path, load_spec_from_path
from timeline_maker.prompt_builder import build_ai_prompt
from timeline_maker.wizard_generate import run_generate_wizard
from timeline_maker.wizard_prompt import run_prompt_wizard, run_prompt_wizard_simple
from timeline_maker.xlsx_builder import build_workbook

console = Console()


def _version_callback(value: bool) -> None:
    if value:
        typer.echo(__version__)
        raise typer.Exit()


app = typer.Typer(
    name="timeline-maker",
    help="Build Gantt-style timeline Excel workbooks and English AI prompt snippets.",
    context_settings={"help_option_names": ["-h", "--help"]},
    invoke_without_command=True,
    no_args_is_help=False,
)


@app.callback()
def _main(
    ctx: typer.Context,
    version: bool = typer.Option(
        False,
        "--version",
        "-V",
        help="Show version and exit.",
        callback=_version_callback,
        is_eager=True,
    ),
) -> None:
    """Timeline Maker — root command."""
    if ctx.invoked_subcommand is None:
        typer.echo(ctx.get_help())
        raise typer.Exit(0)


@app.command("generate")
def generate_cmd(
    from_file: Path | None = typer.Option(
        None,
        "--from",
        "-f",
        exists=True,
        dir_okay=False,
        readable=True,
        help="Path to timeline spec (.yaml / .yml / .json).",
    ),
    interactive: bool = typer.Option(
        False,
        "-i",
        "--interactive",
        help="Run the interactive wizard instead of reading a file.",
    ),
    out: Path = typer.Option(
        Path("timeline.xlsx"),
        "--out",
        "-o",
        help="Output Excel path.",
    ),
    dump_yaml: Path | None = typer.Option(
        None,
        "--dump-yaml",
        help="Optional path to write the resolved spec as YAML.",
    ),
    file_format: str | None = typer.Option(
        None,
        "--format",
        help="File format when extension is ambiguous: yaml | json.",
    ),
) -> None:
    """Generate an .xlsx workbook from a YAML/JSON spec or from the interactive wizard."""
    if (from_file is None) == (not interactive):
        raise typer.BadParameter("Provide exactly one of: --from FILE or --interactive.")
    fmt_arg: Format | None
    if file_format is None:
        fmt_arg = None
    elif file_format not in ("yaml", "json"):
        raise typer.BadParameter("--format must be yaml or json.")
    else:
        fmt_arg = cast(Literal["yaml", "json"], file_format)

    try:
        if interactive:
            spec = run_generate_wizard(console)
        else:
            assert from_file is not None
            spec = load_spec_from_path(from_file, file_format=fmt_arg)
        if dump_yaml is not None:
            dump_spec_to_path(spec, dump_yaml, file_format="yaml")
            console.print(f"[green]Wrote spec YAML to[/green] {dump_yaml}")
        build_workbook(spec, out)
    except typer.BadParameter:
        raise
    except Exception as exc:  # noqa: BLE001 — surface friendly CLI errors
        console.print(f"[bold red]Error:[/bold red] {exc}")
        raise typer.Exit(1) from exc

    console.print(f"[green]Wrote workbook to[/green] {out}")


@app.command("prompt")
def prompt_cmd(
    output: Path | None = typer.Option(
        None,
        "--output",
        "-O",
        help="Write the assembled prompt to a file instead of stdout.",
    ),
    quick: bool = typer.Option(
        False,
        "--quick",
        help="Skip questions and emit a default-stuffed prompt template.",
    ),
    strict: bool = typer.Option(
        False,
        "--strict-markdown",
        help="Ask the model to return YAML only inside a single fenced block.",
    ),
    preview: bool = typer.Option(
        True,
        "--preview/--no-preview",
        help="Show a syntax-highlighted preview in the terminal (still writes --output).",
    ),
) -> None:
    """Build an English LLM prompt you can paste into your AI tool."""
    try:
        params = run_prompt_wizard_simple(console) if quick else run_prompt_wizard(console)
        params.strict_markdown = strict or params.strict_markdown
        text = build_ai_prompt(params)
    except Exception as exc:  # noqa: BLE001
        console.print(f"[bold red]Error:[/bold red] {exc}")
        raise typer.Exit(1) from exc

    if preview:
        console.print(Syntax(text, "markdown", theme="monokai", word_wrap=True))
    if output is not None:
        output.write_text(text, encoding="utf-8")
        console.print(f"[green]Wrote prompt to[/green] {output}")
    elif not preview:
        typer.echo(text)


if __name__ == "__main__":
    app()
