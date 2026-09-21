"""CSV adapter for the fixed-return Upbit risk-management compatibility input."""

from __future__ import annotations

import csv
from math import isfinite
from pathlib import Path

from stockexercise.upbit_risk_management import UpbitRiskManagementInput

_REQUIRED_COLUMNS = {"Index", "ReturnPercent"}


def load_upbit_risk_management_csv(
    path: str | Path,
) -> list[UpbitRiskManagementInput]:
    csv_path = Path(path)
    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        fieldnames = set(reader.fieldnames or ())
        missing = _REQUIRED_COLUMNS - fieldnames
        if missing:
            missing_text = ", ".join(sorted(missing))
            raise ValueError(
                f"missing required Upbit risk-management columns: {missing_text}"
            )

        rows: list[UpbitRiskManagementInput] = []
        for line_number, record in enumerate(reader, start=2):
            try:
                index = int(record["Index"])
                return_percent = float(record["ReturnPercent"])
            except (TypeError, ValueError) as exc:
                raise ValueError(
                    f"invalid Upbit risk-management row at CSV line {line_number}"
                ) from exc

            expected_index = len(rows) + 1
            if index != expected_index:
                raise ValueError(
                    "Upbit risk-management indices must be contiguous and start at 1"
                )
            if not isfinite(return_percent):
                raise ValueError(
                    f"non-finite Upbit risk-management return at CSV line {line_number}"
                )

            rows.append(
                UpbitRiskManagementInput(
                    index=index,
                    return_percent=return_percent,
                )
            )

    if not rows:
        raise ValueError("Upbit risk-management CSV must contain at least one row")

    return rows
