from __future__ import annotations

import re

from rich.console import Console
from rich.prompt import Confirm, IntPrompt, Prompt

from timeline_maker.models import (
    Meta,
    PhaseRow,
    TaskRow,
    TimelineConfig,
    TimelineSpec,
    month_labels_from_start,
)


def _parse_freeze_indices(text: str) -> list[int]:
    text = text.strip()
    if not text:
        return []
    parts = re.split(r"[,\s]+", text)
    out: list[int] = []
    for p in parts:
        if not p:
            continue
        out.append(int(p))
    return sorted(set(out))


def _parse_slots(text: str) -> list[tuple[int, int]]:
    text = text.strip()
    if not text:
        return []
    pairs: list[tuple[int, int]] = []
    for chunk in re.split(r"[,\s]+", text):
        chunk = chunk.strip()
        if not chunk:
            continue
        if ":" in chunk:
            a, b = chunk.split(":", 1)
        elif "_" in chunk:
            a, b = chunk.split("_", 1)
        else:
            raise ValueError(f"Invalid slot token {chunk!r}; use m:w or m_w (e.g. 0:0 0:1).")
        pairs.append((int(a), int(b)))
    return pairs


def run_generate_wizard(console: Console) -> TimelineSpec:
    """Interactive wizard to build a `TimelineSpec` (English prompts)."""
    console.print("[bold]Timeline builder[/bold] — follow the prompts. Empty input uses defaults.")

    sheet_title = Prompt.ask("Excel sheet title", default="Implementation timeline")
    version = Prompt.ask("Version label (meta row)", default="1")
    updated = Prompt.ask("Last updated (meta row)", default="")
    calendar_note = Prompt.ask(
        "Calendar note (meta row)",
        default="Symbolic week columns (not ISO calendar weeks).",
    )
    freeze_meta = Prompt.ask(
        "Freeze note (meta row, human-readable)",
        default="",
    )

    start_year = IntPrompt.ask("Timeline start year", default=2026)
    start_month = IntPrompt.ask("Timeline start month (1-12)", default=5)
    num_months = IntPrompt.ask("Number of month columns", default=11)
    weeks_per_month = IntPrompt.ask("Week slots per month column", default=4)
    freeze_raw = Prompt.ask(
        "Frozen month indices (0-based, comma or space separated; no work shading)",
        default="7 8",
    )
    freeze_month_indices = _parse_freeze_indices(freeze_raw)

    auto_months = Confirm.ask(
        "Auto-generate month header labels from start year/month?",
        default=True,
    )
    if auto_months:
        months = month_labels_from_start(start_year, start_month, num_months)
    else:
        console.print(
            f"Enter exactly {num_months} month labels, one per line. "
            "Finish with a single dot (.) on its own line."
        )
        months = []
        while len(months) < num_months:
            line = Prompt.ask(f"Month label {len(months) + 1}/{num_months}")
            if line.strip() == ".":
                break
            months.append(line.strip())
        if len(months) != num_months:
            raise ValueError(f"Expected {num_months} month labels, got {len(months)}.")

    rows: list[PhaseRow | TaskRow] = []
    console.print("Add rows: [P]hase, [T]ask, or [D]one.")
    while True:
        action = Prompt.ask("Next row", choices=["p", "t", "d"], default="d").lower()
        if action == "d":
            break
        if action == "p":
            label = Prompt.ask("Phase label")
            rows.append(PhaseRow(label=label.strip()))
        else:
            label = Prompt.ask("Task label")
            slot_text = Prompt.ask(
                "Slots as m:w pairs (space-separated), e.g. [cyan]0:0 0:1 1:2[/cyan]",
                default="0:0 0:1",
            )
            rows.append(TaskRow(label=label.strip(), slots=_parse_slots(slot_text)))

    if not rows:
        rows = [
            PhaseRow(label="Example phase"),
            TaskRow(label="Example task", slots=[(0, 0), (0, 1)]),
        ]
        console.print("[yellow]No rows entered — using a minimal example.[/yellow]")

    meta = Meta(
        sheet_title=sheet_title.strip(),
        version=version.strip(),
        updated=updated.strip(),
        calendar_note=calendar_note.strip(),
        freeze_note=freeze_meta.strip(),
    )
    timeline = TimelineConfig(
        start_year=start_year,
        start_month=start_month,
        num_months=num_months,
        weeks_per_month=weeks_per_month,
        freeze_month_indices=freeze_month_indices,
    )
    return TimelineSpec(meta=meta, timeline=timeline, months=months, rows=rows)
