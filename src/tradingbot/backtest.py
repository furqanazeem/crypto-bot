from dataclasses import dataclass

import numpy as np
import pandas as pd

HOURS_PER_YEAR = 24 * 365


@dataclass
class Result:
    equity: pd.Series
    metrics: dict


def max_drawdown(equity: pd.Series) -> float:
    peak = equity.cummax()
    return float((equity / peak - 1).min())


def run_backtest(
    df: pd.DataFrame,
    signal: pd.Series,
    fee: float = 0.001,
    slippage: float = 0.0005,
    periods_per_year: int = HOURS_PER_YEAR,
) -> Result:
    # A signal computed at the close of bar t can only be traded from bar t+1.
    # Shifting by one bar is what prevents look-ahead bias.
    position = signal.shift(1).fillna(0)
    asset_ret = df["close"].pct_change().fillna(0)

    # Every change in position pays a fee plus slippage (entries and exits).
    turnover = position.diff().abs().fillna(position.abs())
    cost = turnover * (fee + slippage)

    strat_ret = position * asset_ret - cost
    equity = (1 + strat_ret).cumprod()

    std = strat_ret.std()
    sharpe = float(strat_ret.mean() / std * np.sqrt(periods_per_year)) if std > 0 else 0.0
    metrics = {
        "total_return": float(equity.iloc[-1] - 1),
        "max_drawdown": max_drawdown(equity),
        "sharpe": sharpe,
        "trades": int(turnover.sum()),  # counts entries and exits, so a round trip is 2
    }
    return Result(equity=equity, metrics=metrics)
