# Timeline Maker

Interactive CLI (Typer + Rich) to build **Gantt-style timeline Excel workbooks** (one sheet, symbolic week columns per month) and to print **English LLM prompt snippets** so an AI can author the same YAML/JSON format.

> **Weeks are symbolic:** each month column is split into `weeks_per_month` slots (default **4**). These are **not** ISO-8601 calendar weeks. Month headers in `months[]` are labels you control (often derived from a start year/month).

## Requirements

- Python **3.11+**

## Install (editable)

```bash
cd timeline-maker
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

The console script **`timeline-maker`** is installed into the active environment.

## Commands

```bash
timeline-maker --help
timeline-maker --version
```

### `generate` — YAML/JSON → `.xlsx`

From a spec file:

```bash
timeline-maker generate --from tests/fixtures/minimal.yaml -o build/timeline.xlsx
```

Optional: also dump the resolved spec as YAML:

```bash
timeline-maker generate --from tests/fixtures/minimal.yaml -o build/timeline.xlsx --dump-yaml build/spec.yaml
```

Interactive wizard (English prompts):

```bash
timeline-maker generate --interactive -o build/custom.xlsx
```

If the input path suffix is ambiguous, pass `--format yaml` or `--format json`.

### `prompt` — copy/paste prompt for an LLM

Full wizard (English):

```bash
timeline-maker prompt --output build/ai-prompt.md
```

Quick defaults (still English), optional strict fenced-YAML instruction:

```bash
timeline-maker prompt --quick --strict-markdown --no-preview > build/ai-prompt.md
```

## Spec format (YAML)

Top-level keys:

| Key | Purpose |
|-----|---------|
| `meta` | `sheet_title`, `version`, `updated`, `calendar_note`, `freeze_note` |
| `timeline` | `start_year`, `start_month` (1–12), `num_months`, `weeks_per_month`, `freeze_month_indices` (0-based month columns with **no** green work shading) |
| `months` | Exactly `num_months` strings — column headers |
| `rows` | Ordered `phase` / `task` rows (discriminated by `kind`) |

Task rows:

```yaml
- kind: task
  label: "Example"
  slots:
    - [0, 0]   # month index 0, week slot 0
    - [1, 3]
```

Slots pointing at **frozen** month indices are accepted but **ignored** when shading cells (same behavior as the reference script).

See [tests/fixtures/minimal.yaml](tests/fixtures/minimal.yaml) for a complete small example.

## Development

```bash
ruff check src tests
ruff format src tests
pytest
```

## License

MIT
