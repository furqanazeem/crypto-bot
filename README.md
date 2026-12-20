# crypto-bot

![tests](https://github.com/furqanazeem/crypto-bot/actions/workflows/test.yml/badge.svg)

An automated crypto trading system built as a learning and portfolio project. It is developed in stages: data pipeline, backtesting, paper trading, then deployment and monitoring. Nothing here trades real money.

## Current status

Stage 1 is complete: a data pipeline that downloads historical candles (OHLCV) from an exchange, stores them in SQLite, and validates them for gaps and duplicates.

## Architecture

```
Exchange API (ccxt) -> downloader -> SQLite -> loader (pandas) -> validation
```

- `src/tradingbot/data.py`: download, storage, loading and gap detection
- `src/tradingbot/download.py`: command-line entry point
- `tests/`: offline unit tests on synthetic data

## Usage

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
python -m tradingbot.download            # BTC/USDT and ETH/USDT, 1h candles since 2023
python -m tradingbot.download --exchange bybit --timeframe 15m
pytest
```

The downloader is resumable: running it again only fetches candles it doesn't already have, and the primary key on (exchange, symbol, timeframe, timestamp) prevents duplicates. The still-open candle is skipped so only finished candles are stored.

## Data quality notes

The Binance 1h dataset for BTC/USDT and ETH/USDT (about 34,800 candles each) contains one gap: a single missing hourly candle on 2023-03-24 at 13:00 UTC, present in both pairs and most likely caused by an exchange-side maintenance window. Gaps are detected and reported rather than silently ignored, so later backtests can account for them.

## Roadmap

- [x] Historical data download and storage
- [x] Data validation and tests
- [x] CI with GitHub Actions
- [ ] Backtesting engine with fees and slippage
- [ ] Strategy evaluation on held-out data
- [ ] Paper trading on an exchange testnet
- [ ] Docker, monitoring and deployment

## Disclaimer

This is an educational project, not financial advice. Most retail trading bots lose money after fees.
