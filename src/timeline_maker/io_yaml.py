from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import ValidationError

from timeline_maker.models import TimelineSpec

Format = Literal["yaml", "json"]


def load_spec_from_path(path: Path, file_format: Format | None = None) -> TimelineSpec:
    """Load a timeline spec from YAML or JSON."""
    text = path.read_text(encoding="utf-8")
    suffix = path.suffix.lower()
    fmt: Format
    if file_format:
        fmt = file_format
    elif suffix in (".yaml", ".yml"):
        fmt = "yaml"
    elif suffix == ".json":
        fmt = "json"
    else:
        raise ValueError(
            f"Cannot infer format from suffix {suffix!r}; use .yaml, .yml, or .json, "
            "or pass format explicitly."
        )
    return load_spec_from_string(text, fmt)


def load_spec_from_string(text: str, file_format: Format) -> TimelineSpec:
    if file_format == "yaml":
        data: Any = yaml.safe_load(text)
    else:
        data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError("Top-level document must be a mapping/object.")
    try:
        return TimelineSpec.model_validate(data)
    except ValidationError as e:
        raise ValueError(str(e)) from e


def dump_spec_to_string(spec: TimelineSpec, file_format: Format) -> str:
    data = spec.model_dump(mode="json")
    if file_format == "yaml":
        return yaml.safe_dump(data, sort_keys=False, allow_unicode=True)
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def dump_spec_to_path(spec: TimelineSpec, path: Path, file_format: Format | None = None) -> None:
    suffix = path.suffix.lower()
    fmt: Format
    if file_format:
        fmt = file_format
    elif suffix in (".yaml", ".yml"):
        fmt = "yaml"
    elif suffix == ".json":
        fmt = "json"
    else:
        raise ValueError(f"Cannot infer format from suffix {suffix!r}.")
    path.write_text(dump_spec_to_string(spec, fmt), encoding="utf-8")
