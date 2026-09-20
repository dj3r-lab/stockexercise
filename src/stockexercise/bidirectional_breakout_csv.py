"""CSV adapter for bidirectional leverage/inverse compatibility fixtures."""

from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path

from stockexercise.bidirectional_breakout import BidirectionalBar

_REQUIRED_COLUMNS = {
    "Date",
    "LeverageOpen",
    "LeverageHigh",
    "LeverageLow",
    "LeverageClose",
    "InverseOpen",
    "InverseHigh",
    "InverseLow",
    "InverseClose",
}


def _optional_float(value: str) -> float | None:
    if value == "":
        return None
    return float(value)


def load_bidirectional_breakout_csv(path: str | Path) -> list[BidirectionalBar]:
    """Load the normalized one-row-per-date bidirectional compatibility input."""

    csv_path = Path(path)
    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        fieldnames = set(reader.fieldnames or ())
        missing = _REQUIRED_COLUMNS - fieldnames
        if missing:
            missing_text = ", ".join(sorted(missing))
            raise ValueError(f"missing required bidirectional columns: {missing_text}")

        rows: list[BidirectionalBar] = []
        for line_number, record in enumerate(reader, start=2):
            try:
                rows.append(
                    BidirectionalBar(
                        date=datetime.strptime(record["Date"], "%Y-%m-%d").date(),
                        leverage_open=_optional_float(record["LeverageOpen"]),
                        leverage_high=_optional_float(record["LeverageHigh"]),
                        leverage_low=_optional_float(record["LeverageLow"]),
                        leverage_close=float(record["LeverageClose"]),
                        inverse_open=_optional_float(record["InverseOpen"]),
                        inverse_high=_optional_float(record["InverseHigh"]),
                        inverse_low=_optional_float(record["InverseLow"]),
                        inverse_close=float(record["InverseClose"]),
                    )
                )
            except (TypeError, ValueError) as exc:
                raise ValueError(
                    f"invalid bidirectional row at CSV line {line_number}"
                ) from exc

    if len(rows) >= 2 and any(
        rows[index - 1].date >= rows[index].date for index in range(1, len(rows))
    ):
        raise ValueError("bidirectional dates must be strictly increasing and unique")

    return rows
