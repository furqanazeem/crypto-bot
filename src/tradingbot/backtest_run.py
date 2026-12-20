import argparse
import itertools

import pandas as pd

from tradingbot.backtest import run_backtest
from tradingbot.data import get_connection, load_candles
from tradingbot.strategies import sma_crossover


def fmt(m: dict) -> str:
    return (
        f"return {m['total_return']:+.1%} | max drawdown {m['max_drawdown']:.1%} "
        f"| sharpe {m['sharpe']:.2f} | trades {m['trades']}"
    )


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--exchange", default="binance")
    p.add_argument("--symbol", default="BTC/USDT")
    p.add_argument("--timeframe", default="1h")
    p.add_argument("--train-frac", type=float, default=0.7)
    args = p.parse_args()

    df = load_candles(get_connection(), args.exchange, args.symbol, args.timeframe)
    split = int(len(df) * args.train_frac)
    train, test = df.iloc[:split], df.iloc[split:]
    print(f"{args.symbol} {args.timeframe}")
    print(f"train: {train.index[0]:%Y-%m-%d} to {train.index[-1]:%Y-%m-%d}")
    print(f"test:  {test.index[0]:%Y-%m-%d} to {test.index[-1]:%Y-%m-%d}\n")

    # Choose parameters using the training period only.
    scores = []
    for fast, slow in itertools.product([10, 20, 30, 50], [100, 200, 300]):
        sig = sma_crossover(df, fast, slow)
        r = run_backtest(train, sig.iloc[:split])
        scores.append((r.metrics["sharpe"], fast, slow))
    _, fast, slow = max(scores)
    print(f"best parameters on train: fast={fast}, slow={slow}\n")

    sig = sma_crossover(df, fast, slow)
    hold_train = pd.Series(1, index=train.index)
    hold_test = pd.Series(1, index=test.index)

    print("TRAIN  strategy :", fmt(run_backtest(train, sig.iloc[:split]).metrics))
    print("TRAIN  buy&hold :", fmt(run_backtest(train, hold_train).metrics))
    print("TEST   strategy :", fmt(run_backtest(test, sig.iloc[split:]).metrics))
    print("TEST   buy&hold :", fmt(run_backtest(test, hold_test).metrics))


if __name__ == "__main__":
    main()
