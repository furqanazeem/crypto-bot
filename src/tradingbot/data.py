import os
import sqlite3

import ccxt
import pandas as pd

DB_PATH = "data/market.db"


def get_connection(db_path: str = DB_PATH) -> sqlite3.Connection:
    if db_path != ":memory:":
        os.makedirs(os.path.dirname(db_path) or ".", exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS candles (
            exchange  TEXT NOT NULL,
            symbol    TEXT NOT NULL,
            timeframe TEXT NOT NULL,
            ts        INTEGER NOT NULL,
            open REAL, high REAL, low REAL, close REAL, volume REAL,
            PRIMARY KEY (exchange, symbol, timeframe, ts)
        )
        """
    )
    return conn


def download(conn, exchange_id: str, symbol: str, timeframe: str, since_iso: str) -> int:
    exchange = getattr(ccxt, exchange_id)({"enableRateLimit": True})
    tf_ms = exchange.parse_timeframe(timeframe) * 1000
    since = exchange.parse8601(since_iso)

    last = conn.execute(
        "SELECT MAX(ts) FROM candles WHERE exchange=? AND symbol=? AND timeframe=?",
        (exchange_id, symbol, timeframe),
    ).fetchone()[0]
    if last is not None:
        since = max(since, last + tf_ms)

    now = exchange.milliseconds()
    total = 0
    while since < now:
        batch = exchange.fetch_ohlcv(symbol, timeframe, since=since, limit=1000)
        batch = [c for c in batch if c[0] + tf_ms <= now]  # drop the unfinished candle
        if not batch:
            break
        conn.executemany(
            "INSERT OR IGNORE INTO candles VALUES (?,?,?,?,?,?,?,?,?)",
            [(exchange_id, symbol, timeframe, *c) for c in batch],
        )
        conn.commit()
        total += len(batch)
        since = batch[-1][0] + tf_ms
    return total


def load_candles(conn, exchange_id: str, symbol: str, timeframe: str) -> pd.DataFrame:
    df = pd.read_sql_query(
        "SELECT ts, open, high, low, close, volume FROM candles "
        "WHERE exchange=? AND symbol=? AND timeframe=? ORDER BY ts",
        conn,
        params=(exchange_id, symbol, timeframe),
    )
    df.index = pd.to_datetime(df.pop("ts"), unit="ms", utc=True)
    df.index.name = "timestamp"
    return df


def find_gaps(df: pd.DataFrame, timeframe: str) -> pd.Series:
    """Return the intervals between candles that differ from the expected timeframe."""
    expected = pd.Timedelta(ccxt.Exchange.parse_timeframe(timeframe), unit="s")
    diffs = df.index.to_series().diff().dropna()
    return diffs[diffs != expected]
