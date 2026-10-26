#!/usr/bin/env python3
"""Build deterministic Gate C characterization for legacy portfolio optimizer cell 0."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import random
import re
import sys
import zipfile
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from xml.etree import ElementTree as ET

LEGACY_REVISION = "7574aea6b09207b9704261338c3da10071d9cc95"
NOTEBOOK_BLOB = "63e686139055ccc3ea72d785dd07a5648029800a"
INITIAL_ASSET = 250_000
SOURCE_TRIALS = 1_751
SOURCE_CAGR_FLOOR = 0.543
INPUTS = (
    (
        "KBSTAR 200에너지화학",
        "실험용/변동성돌파/포폴/KBSTAR 200에너지화학_Asset_20220103-20230516_k=0.2.xlsx",
        "be48ef5176e0ec712aa73c70a7508fee8ae49e37",
    ),
    (
        "KBSTAR 비메모리반도체액티브",
        "실험용/변동성돌파/포폴/KBSTAR 비메모리반도체액티브_Asset_20220103-20230516_k=0.2.xlsx",
        "2fb87774472611d67e30c5c1b313067434559800",
    ),
    (
        "TIGER 200 중공업",
        "실험용/변동성돌파/포폴/TIGER 200 중공업_Asset_20220103-20230516_k=0.2.xlsx",
        "8ac2cc3df3e65d883c910631127e6b069fa16dc5",
    ),
    (
        "TIGER 2차전지테마",
        "실험용/변동성돌파/포폴/TIGER 2차전지테마_Asset_20220103-20230516_k=0.2.xlsx",
        "08a1de07a52056df8bebd6e946a321f22b2b1bbe",
    ),
)

_NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
_REF = re.compile(r"([A-Z]+)([0-9]+)")


@dataclass(frozen=True, slots=True)
class Curve:
    label: str
    source_path: str
    git_blob: str
    raw_sha256: str
    dates: tuple[str, ...]
    assets: tuple[float, ...]


@dataclass(frozen=True, slots=True)
class Eval:
    final_asset: int
    cagr: float
    daily_std: float
    mdd_percent: float
    equity: tuple[int, ...]
    daily_returns: tuple[float, ...]
    running_peaks: tuple[int, ...]
    worst_mdds: tuple[float, ...]


def _col(ref: str) -> int:
    m = _REF.fullmatch(ref)
    if m is None:
        raise ValueError(f"bad cell ref: {ref}")
    n = 0
    for ch in m.group(1):
        n = n * 26 + ord(ch) - ord("A") + 1
    return n - 1


def _shared(z: zipfile.ZipFile) -> list[str]:
    try:
        root = ET.fromstring(z.read("xl/sharedStrings.xml"))
    except KeyError:
        return []
    return [
        "".join(t.text or "" for t in si.iter(f"{{{_NS}}}t")) for si in root.findall(f"{{{_NS}}}si")
    ]


def _value(c: ET.Element, shared: list[str]) -> str | float | int | None:
    t = c.attrib.get("t")
    v = c.find(f"{{{_NS}}}v")
    if t == "inlineStr":
        node = c.find(f".//{{{_NS}}}t")
        return "" if node is None else node.text or ""
    if v is None or v.text is None:
        return None
    raw = v.text
    if t == "s":
        return shared[int(raw)]
    if t == "str":
        return raw
    x = float(raw)
    return int(x) if x.is_integer() else x


def _sheet(path: Path) -> list[list[str | float | int | None]]:
    with zipfile.ZipFile(path) as z:
        shared = _shared(z)
        root = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
    out = []
    for row in root.findall(f".//{{{_NS}}}sheetData/{{{_NS}}}row"):
        cells = {}
        max_i = -1
        for c in row.findall(f"{{{_NS}}}c"):
            i = _col(c.attrib["r"])
            cells[i] = _value(c, shared)
            max_i = max(max_i, i)
        out.append([cells.get(i) for i in range(max_i + 1)])
    return out


def _date(v: object) -> str:
    s = str(v).strip()
    if s.endswith(".0"):
        s = s[:-2]
    datetime.strptime(s, "%Y%m%d")
    return s


def _load(root: Path, spec: tuple[str, str, str]) -> Curve:
    label, rel, blob = spec
    path = root / rel
    rows = _sheet(path)
    header = tuple("" if v is None else str(v) for v in rows[0][:5])
    if header != ("", "Date", "Asset", "CAGR", "MDD"):
        raise ValueError(f"unexpected schema in {rel}: {header!r}")
    dates, assets = [], []
    for row in rows[1:]:
        dates.append(_date(row[1]))
        assets.append(float(row[2]))
    return Curve(
        label, rel, blob, hashlib.sha256(path.read_bytes()).hexdigest(), tuple(dates), tuple(assets)
    )


def _weights(rng: random.Random, n: int) -> tuple[float, ...]:
    theta = [rng.uniform(0, math.pi) for _ in range(n - 2)]
    theta.append(rng.uniform(0, 2 * math.pi))
    xs = []
    xn = math.cos(theta[0])
    for i in range(1, n - 1):
        xs.append(xn)
        xn = math.sqrt(1 - sum(x * x for x in xs)) * math.cos(theta[i])
    xs.append(xn)
    xs.append(math.sqrt(1 - sum(x * x for x in xs)))
    return tuple(x * x for x in xs)


def _eval(weights: tuple[float, ...], curves: tuple[Curve, ...]) -> Eval:
    dates = curves[0].dates
    period = (
        datetime.strptime(dates[-1], "%Y%m%d") - datetime.strptime(dates[0], "%Y%m%d")
    ).days / 365
    equity = [INITIAL_ASSET]
    rets = []
    max_legacy = [0]
    mdds = [0.0]
    peaks = [INITIAL_ASSET]
    worst = [0.0]
    for i in range(1, len(dates)):
        a = int(sum(weights[j] * curves[j].assets[i] for j in range(len(curves))))
        equity.append(a)
        rets.append((equity[-1] - equity[-2]) / equity[-2])
        if a >= max_legacy[-1]:
            max_legacy.append(a)
        dd = 100 * (a - max_legacy[-1]) / max_legacy[-1]
        if dd <= mdds[-1]:
            mdds.append(round(dd, 2))
        peak = max(peaks[-1], a)
        peaks.append(peak)
        worst.append(min(worst[-1], round(100 * (a - peak) / peak, 2)))
    mean = sum(rets) / len(rets)
    std = math.sqrt(sum((r - mean) ** 2 for r in rets) / len(rets))
    final = equity[-1]
    return Eval(
        final,
        (final / INITIAL_ASSET) ** (1 / period) - 1,
        std,
        mdds[-1],
        tuple(equity),
        tuple(rets),
        tuple(peaks),
        tuple(worst),
    )


def _rounded(w: tuple[float, ...]) -> tuple[float, ...]:
    out = [math.trunc(1000 * x) / 1000 for x in w[:-1]]
    out.append(1 - sum(out))
    return tuple(out)


def _csv(path: Path, header: list[str], rows: list[list[object]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def build(legacy_root: Path, output: Path, seed: int) -> None:
    curves = tuple(_load(legacy_root, spec) for spec in INPUTS)
    dates = curves[0].dates
    if any(c.dates != dates for c in curves[1:]):
        raise ValueError("representative input calendars are not exactly equal")
    output.mkdir(parents=True, exist_ok=True)
    _csv(
        output / "input.csv",
        ["Date", *(c.label for c in curves)],
        [[d, *(c.assets[i] for c in curves)] for i, d in enumerate(dates)],
    )
    rng = random.Random(seed)
    trials = []
    eligible = []
    max_cagr = -math.inf
    for i in range(SOURCE_TRIALS):
        w = _weights(rng, len(curves))
        e = _eval(w, curves)
        ok = e.cagr >= SOURCE_CAGR_FLOOR
        max_cagr = max(max_cagr, e.cagr)
        trials.append(
            [
                i,
                *[format(x, ".17g") for x in w],
                e.final_asset,
                format(e.cagr, ".17g"),
                format(e.daily_std, ".17g"),
                format(e.mdd_percent, ".17g"),
                int(ok),
            ]
        )
        if ok:
            eligible.append((i, w, e))
    _csv(
        output / "expected_trials.csv",
        [
            "Trial",
            "Weight1",
            "Weight2",
            "Weight3",
            "Weight4",
            "FinalAsset",
            "CAGR",
            "DailyStd",
            "MDDPercent",
            "Eligible",
        ],
        trials,
    )
    if not eligible:
        raise RuntimeError(f"no eligible candidate; max_cagr={max_cagr:.17g}")
    trial, full_w, full_e = min(eligible, key=lambda x: x[2].daily_std)
    round_w = _rounded(full_w)
    round_e = _eval(round_w, curves)
    rows = []
    for i, d in enumerate(dates):
        ret = "" if i == 0 else format(round_e.daily_returns[i - 1], ".17g")
        rows.append(
            [
                d,
                round_e.equity[i],
                ret,
                round_e.running_peaks[i],
                format(round_e.worst_mdds[i], ".17g"),
            ]
        )
    _csv(
        output / "expected_selected_equity.csv",
        ["Date", "Asset", "DailyReturn", "RunningPeak", "WorstMDDPercent"],
        rows,
    )
    meta = {
        "characterization_only": True,
        "historical_run_recovered": False,
        "source": {
            "legacy_revision": LEGACY_REVISION,
            "notebook_blob": NOTEBOOK_BLOB,
            "cell_index": 0,
            "cell_id": "ed439de7",
        },
        "parameters": {
            "seed": seed,
            "trials": SOURCE_TRIALS,
            "cagr_floor": SOURCE_CAGR_FLOOR,
            "initial_asset_krw": INITIAL_ASSET,
        },
        "inputs": [
            {
                "position": i + 1,
                "label": c.label,
                "path": c.source_path,
                "git_blob": c.git_blob,
                "raw_sha256": c.raw_sha256,
                "rows": len(c.dates),
                "first_date": c.dates[0],
                "last_date": c.dates[-1],
            }
            for i, c in enumerate(curves)
        ],
        "calendar": {
            "rows": len(dates),
            "first_date": dates[0],
            "last_date": dates[-1],
            "all_input_dates_exactly_equal": True,
        },
        "selection": {
            "eligible_count": len(eligible),
            "selected_trial": trial,
            "full_precision_weights": full_w,
            "full_precision_metrics": {
                "final_asset": full_e.final_asset,
                "cagr": full_e.cagr,
                "daily_std": full_e.daily_std,
                "mdd_percent": full_e.mdd_percent,
            },
            "rounded_weights": round_w,
            "rounded_metrics": {
                "final_asset": round_e.final_asset,
                "cagr": round_e.cagr,
                "daily_std": round_e.daily_std,
                "mdd_percent": round_e.mdd_percent,
                "passes_cagr_floor": round_e.cagr >= SOURCE_CAGR_FLOOR,
            },
            "max_sampled_cagr": max_cagr,
        },
    }
    for name in ("input.csv", "expected_trials.csv", "expected_selected_equity.csv"):
        raw = (output / name).read_bytes()
        meta.setdefault("fixtures", {})[name] = {
            "sha256": hashlib.sha256(raw).hexdigest(),
            "bytes": len(raw),
        }
    (output / "metadata.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(meta["selection"], ensure_ascii=False, indent=2))


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--legacy-root", type=Path, default=Path("../stockexercise-legacy"))
    p.add_argument("--output-dir", type=Path, default=Path("tests/fixtures/portfolio_optimizer"))
    p.add_argument("--seed", type=int, default=0)
    a = p.parse_args()
    try:
        build(a.legacy_root.resolve(), a.output_dir, a.seed)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
