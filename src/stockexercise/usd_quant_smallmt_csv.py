"""CSV adapter for normalized SmallMT signal fixtures."""

from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path

from stockexercise.usd_quant_smallmt import SmallMTSignalRow

_REQUIRED_COLUMNS = {"Date", "RemainingCount"}


def load_smallmt_signal_csv(path: str | Path) -> list[SmallMTSignalRow]:
    """Load normalized date/remaining-count SmallMT rows."""

    csv_path = Path(path)
    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        missing = _REQUIRED_COLUMNS - set(reader.fieldnames or ())
        if missing:
            missing_text = ", ".join(sorted(missing))
            raise ValueError(f"missing required SmallMT columns: {missing_text}")

        rows: list[SmallMTSignalRow] = []
        for line_number, record in enumerate(reader, start=2):
            try:
                day = datetime.strptime(record["Date"], "%Y-%m-%d").date()
                remaining_count = int(record["RemainingCount"])
            except (TypeError, ValueError) as exc:
                raise ValueError(
                    f"invalid SmallMT row at CSV line {line_number}"
                ) from exc
            rows.append(SmallMTSignalRow(day, remaining_count))

    if len(rows) >= 2 and any(
        rows[index - 1].date >= rows[index].date for index in range(1, len(rows))
    ):
        raise ValueError("SmallMT dates must be strictly increasing and unique")

    if any(row.remaining_count < 0 for row in rows):
        raise ValueError("SmallMT remaining_count must be non-negative")
    return rows
