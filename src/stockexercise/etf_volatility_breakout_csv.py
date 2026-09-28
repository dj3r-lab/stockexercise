"""CSV adapter for ETF volatility-breakout compatibility inputs."""

from __future__ import annotations

import csv
from datetime import date, datetime
from pathlib import Path

from stockexercise.etf_volatility_breakout import ETFVolatilityBreakoutBar

_REQUIRED_COLUMNS = {"Date", "Open", "High", "Low", "Close"}


def _parse_date(value: str) -> date:
    return datetime.strptime(value, "%Y%m%d").date()


def load_etf_volatility_breakout_csv(path: str | Path) -> list[ETFVolatilityBreakoutBar]:
    csv_path = Path(path)
    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        fieldnames = set(reader.fieldnames or ())
        missing = _REQUIRED_COLUMNS - fieldnames
        if missing:
            missing_text = ", ".join(sorted(missing))
            raise ValueError(f"missing required ETF volatility-breakout columns: {missing_text}")

        rows: list[ETFVolatilityBreakoutBar] = []
        previous_date: date | None = None
        for line_number, record in enumerate(reader, start=2):
            try:
                parsed = ETFVolatilityBreakoutBar(
                    date=_parse_date(record["Date"]),
                    open=int(record["Open"]),
                    high=int(record["High"]),
                    low=int(record["Low"]),
                    close=int(record["Close"]),
                )
            except (TypeError, ValueError) as exc:
                raise ValueError(
                    f"invalid ETF volatility-breakout row at CSV line {line_number}"
                ) from exc

            if previous_date is not None and parsed.date <= previous_date:
                raise ValueError(
                    "ETF volatility-breakout dates must be strictly increasing and unique"
                )
            previous_date = parsed.date
            rows.append(parsed)

    return rows
