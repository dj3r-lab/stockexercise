"""Smoke-test the two headline comparisons with the packaged runners and local fixtures."""

import runpy
from pathlib import Path

import pytest


def test_review_example(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    script = Path(__file__).resolve().parents[1] / "examples" / "review_backtests.py"
    monkeypatch.chdir(tmp_path)
    runpy.run_path(str(script), run_name="__main__")
    report = capsys.readouterr().out

    assert "3,897 dates | 2007-01-02 to 2022-10-07" in report
    assert "Same-day exits / entries: 83/83 -> 0/44" in report
    assert "Negative USD holding days: 3 -> 0" in report
    assert "Negative KRW balance days after correction: 3" in report
    assert "2022-07-01  -13,574.67 KRW" in report

    # The comparison includes all draws, even those that miss the CAGR floor.
    assert "1,751 draws | seed 0" in report
    assert [line.split() for line in report.splitlines()[-4:]] == [
        ["1", "50.11%", "24.93%"],
        ["2", "25.21%", "25.05%"],
        ["3", "12.62%", "25.09%"],
        ["4", "12.06%", "24.94%"],
    ]
    assert not list(tmp_path.iterdir())
