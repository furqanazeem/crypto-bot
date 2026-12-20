import pandas as pd


def sma_crossover(df: pd.DataFrame, fast: int = 20, slow: int = 50) -> pd.Series:
    """Long (1) when the fast moving average is above the slow one, otherwise flat (0)."""
    fast_ma = df["close"].rolling(fast).mean()
    slow_ma = df["close"].rolling(slow).mean()
    signal = (fast_ma > slow_ma).astype(int)
    signal[slow_ma.isna()] = 0  # no signal until the slow average has enough data
    return signal
