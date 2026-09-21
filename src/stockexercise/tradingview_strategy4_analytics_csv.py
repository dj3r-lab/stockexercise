"""CSV adapter for TradingView strategy-4 normalized account-state inputs."""

from __future__ import annotations

import csv
from datetime import date, datetime
from math import isfinite
from pathlib import Path

from stockexercise.tradingview_strategy4_analytics import TradingViewStrategy4State

_REQUIRED_COLUMNS = {"Date", "Event", "Cash", "BTC", "BTCPrice"}
_VALID_EVENTS = {"LONG", "CLOSE", "NONE"}


def _parse_date(value: str) -> date:
    return datetime.strptime(value, "%Y-%m-%d").date()


def load_tradingview_strategy4_analytics_csv(
    path: str | Path,
) -> list[TradingViewStrategy4State]:
    csv_path = Path(path)
    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        fieldnames = set(reader.fieldnames or ())
        missing = _REQUIRED_COLUMNS - fieldnames
        if missing:
            missing_text = ", ".join(sorted(missing))
            raise ValueError(f"missing required TradingView strategy4 columns: {missing_text}")

        rows: list[TradingViewStrategy4State] = []
        previous_date: date | None = None
        for line_number, record in enumerate(reader, start=2):
            try:
                parsed_date = _parse_date(record["Date"])
                event = record["Event"]
                cash = float(record["Cash"])
                btc = float(record["BTC"])
                btc_price = float(record["BTCPrice"])
            except (TypeError, ValueError) as exc:
                raise ValueError(
                    f"invalid TradingView strategy4 row at CSV line {line_number}"
                ) from exc

            if event not in _VALID_EVENTS:
                raise ValueError(
                    f"invalid TradingView strategy4 event at CSV line {line_number}"
                )
            if not all(isfinite(value) for value in (cash, btc, btc_price)):
                raise ValueError(
                    f"non-finite TradingView strategy4 value at CSV line {line_number}"
                )
            if btc < 0:
                raise ValueError(f"negative BTC at CSV line {line_number}")
            if btc_price <= 0:
                raise ValueError(f"non-positive BTCPrice at CSV line {line_number}")
            if previous_date is not None and parsed_date <= previous_date:
                raise ValueError(
                    "TradingView strategy4 dates must be strictly increasing and unique"
                )

            rows.append(
                TradingViewStrategy4State(
                    date=parsed_date,
                    event=event,
                    cash=cash,
                    btc=btc,
                    btc_price=btc_price,
                )
            )
            previous_date = parsed_date

    return rows
