"""CSV input adapter for BTC volatility-breakout fixtures and research inputs."""

from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path

from stockexercise.volatility_breakout import VolatilityBreakoutBar

_REQUIRED_COLUMNS = {"Date", "open", "high", "low", "close"}


def load_volatility_breakout_csv(path: str | Path) -> list[VolatilityBreakoutBar]:
    csv_path = Path(path)
    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        fieldnames = set(reader.fieldnames or ())
        missing = _REQUIRED_COLUMNS - fieldnames
        if missing:
            missing_text = ", ".join(sorted(missing))
            raise ValueError(f"missing required volatility-breakout columns: {missing_text}")

        rows: list[VolatilityBreakoutBar] = []
        for line_number, record in enumerate(reader, start=2):
            try:
                parsed_date = datetime.strptime(record["Date"], "%Y%m%d").date()
                rows.append(
                    VolatilityBreakoutBar(
                        date=parsed_date,
                        open=int(record["open"]),
                        high=int(record["high"]),
                        low=int(record["low"]),
                        close=int(record["close"]),
                    )
                )
            except (TypeError, ValueError) as exc:
                raise ValueError(
                    f"invalid volatility-breakout row at CSV line {line_number}"
                ) from exc

    return rows
