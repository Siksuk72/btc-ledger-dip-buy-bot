# BTC Ledger Bot — Dip-Buy + Confirmed-Ride

Entry for the make.fun bounty **"BTC Ledger: Trade 14 Assets, Keep the Most
BTC"** (`u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4`).

A rule-based trading bot that starts with 1 BTC of paper money and trades ETH,
SOL and RAY against BTC on 15-minute candles. It buys dips below slow moving
averages (core leg: 2% below the 72-bar average, 50% of holdings; scout leg: 1%
below the 24-bar average, 25% of holdings) and rides recoveries with trailing
stops (5% / 3%) and a 2% hard stop. See [STRATEGY.md](STRATEGY.md) for the full
reasoning, walk-forward evidence, and local results.

## Run

```sh
python3 main.py < candles.ndjson
```

Reads one JSON candle per line on stdin
(`{"asset":"ETH","t":...,"open":"...","high":"...","low":"...","close":"...","volume":"0"}`)
and writes one JSON decision per line on stdout
(`{"action":"hold"}` | `{"action":"buy","pct":N}` | `{"action":"sell","pct":N}`).

Python 3.13, standard library only, no network, deterministic.

## Local results (dev window, Dec 1–4 2026)

- Score **1.0744** (final BTC 1.1043, worst drawdown 2.70%, 5 filled trades)
  in an exact-integer replay of the kit's dev dataset.
- Time-reversed (declining) window: score 0.991 — downside bounded by stops.

## License

MIT — see [LICENSE](LICENSE).
