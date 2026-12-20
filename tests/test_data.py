import pandas as pd

from tradingbot.data import find_gaps, get_connection, load_candles

HOUR = 3_600_000


def _insert(conn, timestamps):
    conn.executemany(
        "INSERT OR IGNORE INTO candles VALUES ('x','BTC/USDT','1h',?,1,2,0.5,1.5,10)",
        [(t,) for t in timestamps],
    )
    conn.commit()


def test_no_gaps_in_continuous_data():
    conn = get_connection(":memory:")
    _insert(conn, [i * HOUR for i in range(10)])
    df = load_candles(conn, "x", "BTC/USDT", "1h")
    assert len(df) == 10
    assert find_gaps(df, "1h").empty


def test_gap_is_detected():
    conn = get_connection(":memory:")
    _insert(conn, [0, HOUR, 2 * HOUR, 5 * HOUR])  # hours 3 and 4 missing
    df = load_candles(conn, "x", "BTC/USDT", "1h")
    gaps = find_gaps(df, "1h")
    assert len(gaps) == 1
    assert gaps.iloc[0] == pd.Timedelta(hours=3)


def test_duplicates_are_ignored():
    conn = get_connection(":memory:")
    _insert(conn, [0, HOUR, HOUR, 2 * HOUR])
    df = load_candles(conn, "x", "BTC/USDT", "1h")
    assert len(df) == 3
    assert df.index.is_unique
