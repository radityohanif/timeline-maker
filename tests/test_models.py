from pathlib import Path

from timeline_maker.io_yaml import load_spec_from_path
from timeline_maker.models import TaskRow

FIXTURE = Path(__file__).parent / "fixtures" / "minimal.yaml"


def test_load_fixture_roundtrip_keys() -> None:
    spec = load_spec_from_path(FIXTURE)
    assert spec.meta.sheet_title == "Test timeline"
    assert spec.timeline.num_months == 3
    assert spec.timeline.freeze_month_indices == [1]
    assert len(spec.months) == 3
    assert len(spec.rows) == 2


def test_effective_slots_drop_freeze() -> None:
    spec = load_spec_from_path(FIXTURE)
    row = spec.rows[1]
    assert isinstance(row, TaskRow)
    eff = spec.effective_task_slots(row)
    assert (0, 0) in eff
    assert (1, 0) not in eff
