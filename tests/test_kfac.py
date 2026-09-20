from datetime import date

import pytest

from stockexercise.kfac import KFACConfig, KFACPrice, run_kfac_backtest


def test_rejects_non_monotonic_or_duplicate_dates() -> None:
    duplicate = [
        KFACPrice(date(2024, 1, 1), 100.0),
        KFACPrice(date(2024, 1, 1), 101.0),
    ]
    decreasing = [
        KFACPrice(date(2024, 1, 2), 100.0),
        KFACPrice(date(2024, 1, 1), 101.0),
    ]

    with pytest.raises(ValueError, match="strictly increasing"):
        run_kfac_backtest(duplicate)
    with pytest.raises(ValueError, match="strictly increasing"):
        run_kfac_backtest(decreasing)


def test_explicit_warmup_preserves_legacy_signal_outcome() -> None:
    prices = [
        KFACPrice(date(2024, 1, day), close)
        for day, close in enumerate([10.0, 11.0, 12.0, 13.0, 14.0], start=1)
    ]

    result = run_kfac_backtest(
        prices,
        KFACConfig(initial_cash=250.0, trade_notional=100.0, fee_rate=0.0005),
    )

    assert [row.sma for row in result.rows[:4]] == [None, None, None, None]
    assert [row.action for row in result.rows[:4]] == [None, None, None, None]
    assert result.rows[4].sma == pytest.approx(12.0)
    assert result.rows[4].action == "BUY"
    assert result.rows[4].cash == pytest.approx(149.95)
    assert result.rows[4].btc == pytest.approx(100.0 / 14.0)
    assert result.rows[4].equity == 249.95


def test_same_close_buy_and_sell_fee_accounting() -> None:
    prices = [
        KFACPrice(date(2024, 1, day), close)
        for day, close in enumerate([10.0, 10.0, 10.0, 10.0, 10.0, 8.0], start=1)
    ]

    result = run_kfac_backtest(
        prices,
        KFACConfig(initial_cash=250.0, trade_notional=100.0, fee_rate=0.0005),
    )

    assert [(trade.side, trade.price) for trade in result.trades] == [
        ("BUY", 10.0),
        ("SELL", 8.0),
    ]
    assert result.trades[0].cash_after == pytest.approx(149.95)
    assert result.trades[0].btc_after == pytest.approx(10.0)
    assert result.trades[1].cash_after == pytest.approx(229.91)
    assert result.trades[1].btc_after == 0.0
    assert result.final_equity == 229.91



def test_mdd_and_cagr_follow_legacy_formulas() -> None:
    prices = [
        KFACPrice(date(2024, 1, day), close)
        for day, close in enumerate([10.0, 10.0, 10.0, 10.0, 10.0, 8.0], start=1)
    ]
    config = KFACConfig(initial_cash=250.0, trade_notional=100.0, fee_rate=0.0005)

    result = run_kfac_backtest(prices, config)

    expected_cagr = (229.91 / 250.0) ** (1 / (5 / 365)) - 1
    assert result.mdd == -8.04
    assert result.cagr == pytest.approx(expected_cagr, abs=1e-12)
