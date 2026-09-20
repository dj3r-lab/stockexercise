"""CSV input adapter for inverse-ETF compatibility fixtures."""

from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path

from stockexercise.inverse_etf import InverseETFBar

_REQUIRED_COLUMNS = {
    "Date",
    "InverseOpen",
    "InverseClose",
    "KOSPIOpen",
    "KOSPIClose",
}


def load_inverse_etf_csv(path: str | Path) -> list[InverseETFBar]:
    """Load one-row-per-date aligned inverse/KOSPI inputs and normalize chronology."""

    csv_path = Path(path)
    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        fieldnames = set(reader.fieldnames or ())
        missing = _REQUIRED_COLUMNS - fieldnames
        if missing:
            missing_text = ", ".join(sorted(missing))
            raise ValueError(f"missing required inverse-ETF columns: {missing_text}")

        rows: list[InverseETFBar] = []
        for line_number, record in enumerate(reader, start=2):
            try:
                rows.append(
                    InverseETFBar(
                        date=datetime.strptime(record["Date"], "%Y-%m-%d").date(),
                        inverse_open=int(record["InverseOpen"]),
                        inverse_close=int(record["InverseClose"]),
                        kospi_open=float(record["KOSPIOpen"]),
                        kospi_close=float(record["KOSPIClose"]),
                    )
                )
            except (TypeError, ValueError) as exc:
                raise ValueError(f"invalid inverse-ETF row at CSV line {line_number}") from exc

    if len(rows) >= 2:
        increasing = all(rows[i - 1].date < rows[i].date for i in range(1, len(rows)))
        decreasing = all(rows[i - 1].date > rows[i].date for i in range(1, len(rows)))
        if decreasing:
            rows.reverse()
        elif not increasing:
            raise ValueError("inverse-ETF dates must be strictly monotonic and unique")

    return rows
