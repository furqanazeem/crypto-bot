# crypto-bot

![tests](https://github.com/furqanazeem/crypto-bot/actions/workflows/test.yml/badge.svg)

An automated crypto trading system built as a learning and portfolio project. It is developed in stages: data pipeline, backtesting, paper trading, then deployment and monitoring. Nothing here trades real money.

## Current status

Stages 1 and 2 are complete. The project has a resumable data pipeline with validation, and a backtesting engine that models fees and slippage, avoids look-ahead bias, and evaluates strategies on data they were not tuned on. The first strategy (SMA crossover) was evaluated and did not beat buy-and-hold. See Results below.

## Architecture

```
Exchange API (ccxt) -> downloader -> SQLite -> loader (pandas) -> validation
                                                     |
                                   strategy -> signal -> backtester -> metrics / plots
```

- `src/tradingbot/data.py`: download, storage, loading and gap detection
- `src/tradingbot/download.py`: command-line entry point for the downloader
- `src/tradingbot/strategies.py`: trading strategies (SMA crossover so far)
- `src/tradingbot/backtest.py`: backtesting engine and performance metrics
- `src/tradingbot/backtest_run.py`: train/test evaluation with parameter search on the training period only
- `src/tradingbot/plot_equity.py`: equity curve chart, strategy against buy-and-hold
- `tests/`: offline unit tests on synthetic data

## Usage

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

python -m tradingbot.download            # BTC/USDT and ETH/USDT, 1h candles since 2023
python -m tradingbot.backtest_run        # parameter search on train data, evaluation on test data
python -m tradingbot.plot_equity         # writes docs/equity_curve.png
pytest
```

The downloader is resumable: running it again only fetches candles it does not already have, and the primary key on (exchange, symbol, timeframe, timestamp) prevents duplicates. The still-open candle is skipped so only finished candles are stored. Other exchanges and timeframes can be selected with `--exchange` and `--timeframe`.

## Backtesting method

- **No look-ahead bias:** a signal computed at the close of a bar is only traded from the next bar.
- **Costs:** every entry and exit pays a 0.1% fee plus 0.05% slippage (0.15% per trade).
- **Train/test split:** parameters are chosen using the first 70% of the data only. The remaining 30% is used once, at the end, to evaluate the chosen parameters.
- **Metrics:** total return, maximum drawdown, Sharpe ratio (annualised from hourly returns) and number of trades, with entries and exits counted separately. Every strategy is compared against buy-and-hold over the same period.

## Data quality notes

The Binance 1h dataset for BTC/USDT and ETH/USDT (about 34,800 candles each, from 2023-01-01) contains one gap: a single missing hourly candle on 2023-03-24 at 13:00 UTC, present in both pairs and most likely caused by an exchange-side maintenance window. Gaps are detected and reported rather than silently ignored, so backtests can account for them.

## Results

![Equity curves](docs/equity_curve.png)

SMA crossover on BTC/USDT 1h candles, with parameters chosen on the training period by Sharpe ratio (fast=50, slow=100):

| Period | Strategy return | Buy-and-hold return | Strategy Sharpe | Buy-and-hold Sharpe | Trades |
|---|---|---|---|---|---|
| Train (2023-01-01 to 2025-10-11) | +291.3% | +575.5% | 1.59 | 1.70 | 284 |
| Test (2025-10-11 to 2026-12-20) | -58.0% | -58.5% | -2.37 | -1.33 | 125 |

The strategy did not beat buy-and-hold, even on the data it was tuned on. On unseen data it lost about as much as holding, with a worse risk-adjusted result. Fees and slippage (0.15% per trade) and whipsaw losses in choppy markets explain much of the gap. The best parameters also sat at the edge of the search grid, so the grid should be widened before drawing firm conclusions.

Conclusion: no edge found. The value of this stage is the evaluation framework (look-ahead protection, realistic costs, held-out testing), not the strategy itself. These results come from one market and one time period and are not conclusive either way.

## Roadmap

- [x] Historical data download and storage
- [x] Data validation and tests
- [x] CI with GitHub Actions
- [x] Backtesting engine with fees and slippage
- [x] Strategy evaluation on held-out data
- [ ] Parameter sensitivity heatmap
- [ ] Second strategy (RSI mean reversion) for comparison
- [ ] Paper trading on an exchange testnet
- [ ] Docker, monitoring and deployment

## Disclaimer

This is an educational project, not financial advice. Most retail trading bots lose money after fees.
