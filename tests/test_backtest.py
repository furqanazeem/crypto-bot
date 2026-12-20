import pandas as pd
import pytest

from tradingbot.backtest import max_drawdown, run_backtest
from tradingbot.strategies import sma_crossover


def _df(prices):
    return pd.DataFrame({"close": prices}, index=pd.RangeIndex(len(prices)))


def test_no_lookahead():
    # Price jumps on bar 2. A signal that only appears on bar 2 must not capture that jump.
    df = _df([100, 100, 110, 110])
    signal = pd.Series([0, 0, 1, 1])
    r = run_backtest(df, signal, fee=0, slippage=0)
    assert r.equity.iloc[-1] == pytest.approx(1.0)


def test_fee_is_charged_on_entry():
    df = _df([100, 100, 100, 100])
    signal = pd.Series([1, 1, 1, 1])
    r = run_backtest(df, signal, fee=0.001, slippage=0)
    assert r.equity.iloc[-1] == pytest.approx(0.999)


def test_max_drawdown():
    assert max_drawdown(pd.Series([1, 1.2, 0.6, 0.9])) == pytest.approx(-0.5)


def test_sma_signal_is_flat_until_warmed_up():
    df = _df(list(range(1, 31)))
    signal = sma_crossover(df, fast=3, slow=10)
    assert (signal.iloc[:9] == 0).all()
