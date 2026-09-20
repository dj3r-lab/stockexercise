"""CSV adapters for the USD/quant 50:50 compatibility fixtures."""

from __future__ import annotations

import csv
from datetime import date, datetime
from pathlib import Path

from stockexercise.usd_quant_50_50 import FXRateRow, QuantEquityRow

_FX_REQUIRED_COLUMNS = {"Date", "Open", "Close"}
_QUANT_REQUIRED_COLUMNS = {"Date", "TotalAsset"}


def _parse_date(value: str) -> date:
    return datetime.strptime(value, "%Y-%m-%d").date()


def _check_columns(fieldnames: list[str] | None, required: set[str], label: str) -> None:
    missing = required - set(fieldnames or ())
    if missing:
        missing_text = ", ".join(sorted(missing))
        raise ValueError(f"missing required {label} columns: {missing_text}")


def load_fx_rates_csv(path: str | Path) -> list[FXRateRow]:
    """Load normalized FX date/open/close rows."""

    csv_path = Path(path)
    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        _check_columns(reader.fieldnames, _FX_REQUIRED_COLUMNS, "FX")
        rows: list[FXRateRow] = []
        for line_number, record in enumerate(reader, start=2):
            try:
                rows.append(
                    FXRateRow(
                        date=_parse_date(record["Date"]),
                        open=float(record["Open"]),
                        close=float(record["Close"]),
                    )
                )
            except (TypeError, ValueError) as exc:
                raise ValueError(f"invalid FX row at CSV line {line_number}") from exc

    if len(rows) >= 2 and any(
        rows[index - 1].date >= rows[index].date for index in range(1, len(rows))
    ):
        raise ValueError("FX dates must be strictly increasing and unique")
    return rows


def load_quant_equity_csv(path: str | Path) -> list[QuantEquityRow]:
    """Load normalized quant date/total-asset rows."""

    csv_path = Path(path)
    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        _check_columns(reader.fieldnames, _QUANT_REQUIRED_COLUMNS, "quant")
        rows: list[QuantEquityRow] = []
        for line_number, record in enumerate(reader, start=2):
            try:
                rows.append(
                    QuantEquityRow(
                        date=_parse_date(record["Date"]),
                        total_asset=float(record["TotalAsset"]),
                    )
                )
            except (TypeError, ValueError) as exc:
                raise ValueError(f"invalid quant row at CSV line {line_number}") from exc

    if len(rows) >= 2 and any(
        rows[index - 1].date >= rows[index].date for index in range(1, len(rows))
    ):
        raise ValueError("quant dates must be strictly increasing and unique")
    return rows
