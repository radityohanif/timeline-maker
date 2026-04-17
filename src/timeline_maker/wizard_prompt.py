from __future__ import annotations

from rich.console import Console
from rich.prompt import Confirm, IntPrompt, Prompt

from timeline_maker.prompt_builder import PromptParams


def run_prompt_wizard(console: Console) -> PromptParams:
    """Collect fields for the AI prompt (all English strings)."""
    console.print(
        "[bold]Prompt builder[/bold] — answer a few questions, or press Enter to accept defaults."
    )
    title = Prompt.ask("Timeline working title", default="Implementation timeline")
    start = Prompt.ask(
        "Start anchor (free text, e.g. ISO date or month name)",
        default="2026-05-01",
    )
    use_weeks = Confirm.ask("Describe duration in weeks instead of months?", default=False)
    if use_weeks:
        weeks = IntPrompt.ask("Duration in weeks (integer)", default=16)
        duration_note = f"About {weeks} week(s) (planning note; grid still uses month columns)."
    else:
        months = IntPrompt.ask("Duration in months (integer columns)", default=11)
        duration_note = f"About {months} month column(s) on the Gantt grid."

    freeze = Prompt.ask(
        "Freeze / blackout description (free text, e.g. 'December–January operational freeze')",
        default="None",
    )
    wpm = IntPrompt.ask("Symbolic weeks per month column", default=4)
    strict = Confirm.ask(
        "Require strict markdown (YAML only inside one ```yaml fence in the model reply)?",
        default=False,
    )
    return PromptParams(
        timeline_title=title.strip(),
        start_date_note=start.strip(),
        duration_note=duration_note,
        freeze_note=freeze.strip(),
        weeks_per_month=wpm,
        strict_markdown=strict,
    )


def run_prompt_wizard_simple(console: Console) -> PromptParams:
    """Skip-heavy path: only essentials with defaults."""
    console.print("[dim]Using quick defaults — edit the printed prompt as needed.[/dim]")
    return PromptParams(
        timeline_title="Implementation timeline",
        start_date_note="2026-05-01",
        duration_note="About 11 month columns on the Gantt grid.",
        freeze_note="None",
        weeks_per_month=4,
        strict_markdown=False,
    )
