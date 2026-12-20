import argparse
import os

import matplotlib

matplotlib.use("Agg")  # render to a file, no display needed
import matplotlib.pyplot as plt
import pandas as pd

from tradingbot.backtest import run_backtest
from tradingbot.data import get_connection, load_candles
from tradingbot.strategies import sma_crossover


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--exchange", default="binance")
    p.add_argument("--symbol", default="BTC/USDT")
    p.add_argument("--timeframe", default="1h")
    p.add_argument("--fast", type=int, default=50)
    p.add_argument("--slow", type=int, default=100)
    p.add_argument("--train-frac", type=float, default=0.7)
    p.add_argument("--out", default="docs/equity_curve.png")
    args = p.parse_args()

    df = load_candles(get_connection(), args.exchange, args.symbol, args.timeframe)
    split = int(len(df) * args.train_frac)

    signal = sma_crossover(df, args.fast, args.slow)
    strategy = run_backtest(df, signal).equity
    hold = run_backtest(df, pd.Series(1, index=df.index)).equity

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(strategy.index, strategy, label=f"SMA {args.fast}/{args.slow} crossover")
    ax.plot(hold.index, hold, label="Buy and hold")
    ax.axvline(df.index[split], linestyle="--", color="gray")
    ax.text(df.index[split], ax.get_ylim()[1], " test period ->", va="top", color="gray")
    ax.set_yscale("log")
    ax.set_ylabel("Equity (start = 1, log scale)")
    ax.set_title(f"{args.symbol} {args.timeframe}: after fees and slippage")
    ax.legend()
    ax.grid(alpha=0.3)

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    fig.tight_layout()
    fig.savefig(args.out, dpi=150)
    print(f"saved {args.out}")


if __name__ == "__main__":
    main()
