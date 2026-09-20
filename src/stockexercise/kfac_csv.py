"""CSV input adapter for deterministic KFAC fixtures and research inputs."""

from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path

from stockexercise.kfac import KFACPrice

_REQUIRED_COLUMNS = {"Date", "close"}


def load_kfac_csv(path: str | Path) -> list[KFACPrice]:
    """Load normalized KFAC rows from a CSV containing Date and close columns."""

    csv_path = Path(path)
    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        fieldnames = set(reader.fieldnames or ())
        missing = _REQUIRED_COLUMNS - fieldnames
        if missing:
            missing_text = ", ".join(sorted(missing))
            raise ValueError(f"missing required KFAC columns: {missing_text}")

        rows: list[KFACPrice] = []
        for line_number, record in enumerate(reader, start=2):
            try:
                parsed_date = datetime.strptime(record["Date"], "%Y%m%d").date()
                close = float(record["close"])
            except (TypeError, ValueError) as exc:
                raise ValueError(f"invalid KFAC row at CSV line {line_number}") from exc
            rows.append(KFACPrice(date=parsed_date, close=close))

    return rows
