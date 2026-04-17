from __future__ import annotations

from pathlib import Path

from openpyxl import load_workbook

from timeline_maker.io_yaml import load_spec_from_path
from timeline_maker.models import TaskRow
from timeline_maker.xlsx_builder import build_workbook

FIXTURE = Path(__file__).parent / "fixtures" / "minimal.yaml"


def test_build_workbook_smoke(tmp_path: Path) -> None:
    spec = load_spec_from_path(FIXTURE)
    out = tmp_path / "out.xlsx"
    build_workbook(spec, out)
    wb = load_workbook(out)
    ws = wb.active
    assert ws.title == "Test timeline"
    assert ws["A6"].value == "No"
    assert ws["B8"].value == "Phase A"
    assert ws["B9"].value == "Task one"
    task = spec.rows[1]
    assert isinstance(task, TaskRow)
    assert (1, 0) not in spec.effective_task_slots(task)
