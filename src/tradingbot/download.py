import argparse

from tradingbot.data import download, find_gaps, get_connection, load_candles


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--exchange", default="binance")
    p.add_argument("--symbols", nargs="+", default=["BTC/USDT", "ETH/USDT"])
    p.add_argument("--timeframe", default="1h")
    p.add_argument("--since", default="2023-01-01T00:00:00Z")
    args = p.parse_args()

    conn = get_connection()
    for symbol in args.symbols:
        n = download(conn, args.exchange, symbol, args.timeframe, args.since)
        df = load_candles(conn, args.exchange, symbol, args.timeframe)
        gaps = find_gaps(df, args.timeframe)
        print(f"{symbol}: +{n} new, {len(df)} total, {len(gaps)} gaps")


if __name__ == "__main__":
    main()
