# Data sources and sharing

[한국어](README.ko.md) · [Project overview](../README.md) · [Validation](../docs/validation.md)

Keep raw downloads in `raw/` and locally derived files in `processed/`. Both directories are ignored apart from their placeholders. Large raw or generated market datasets stay outside Git. For new data, record the source, acquisition method, date range, field definitions and redistribution conditions.

## What the repository includes

The tests use small, fixed inputs and expected results under [tests/fixtures](../tests/fixtures/). The [example](../examples/review_backtests.py) reads those files without contacting a data provider. Acquisition and regeneration from the private archive are separate activities.

| Material | Source and interpretation |
|---|---|
| Historical prices and fundamentals | [BTC](../tests/fixtures/kfac/metadata.json), [ETF](../tests/fixtures/etf_volatility_breakout/metadata.json), [small-cap indices](../tests/fixtures/small_cap_market_timing/metadata.json) and [financial statements](../tests/fixtures/domestic_fundamental_factors/metadata.json) include observations extracted from older files. |
| SmallMT example | [FX and equity series](../tests/fixtures/usd_quant_50_50/metadata.json) align with [timing signals and legacy states](../tests/fixtures/usd_quant_smallmt/metadata.json). A [separate reference](../tests/fixtures/usd_quant_smallmt/corrected_metadata.json) specifies the corrected behavior. |
| Portfolio example | [Four historical strategy curves](../tests/fixtures/portfolio_optimizer/metadata.json) serve as inputs. The legacy sampler was replayed with seed 0 to create the reference. The seed of the original experiment is unknown. |
| Synthetic selection example | [Domestic stock candidates](../tests/fixtures/domestic_equity_selection/metadata.json) test ranking and availability rules on invented records. The [integration test](../tests/test_domestic_factor_selection_integration.py) also uses synthetic inputs. |
| Other saved paths | [TradingView](../tests/fixtures/tradingview_strategy4_accounting_analytics/metadata.json) begins with saved account states. The source of the [Upbit return sequence](../tests/fixtures/upbit_risk_management/metadata.json) beyond the notebook remains unverified. |

## External sharing

The repository is private. The fixture metadata identifies historical inputs but does not establish permission to redistribute them. Before sharing externally, check provider terms for inputs and derived series, inspect past file versions for sensitive content and review author contact information in Git history. For a demonstration without historical market data, the synthetic selection test above is a suitable starting point.
