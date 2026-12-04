# STRATEGY.md — Dip-Buy + Confirmed-Ride Bot

## What the bot does

The bot only ever goes long ETH, SOL or RAY against BTC, and only on a dip below
a slow moving average: it buys fear, then rides the recovery with a wide trailing
stop. Two legs per asset, decided independently per asset:

- **CORE leg** — price 2% below its 72-bar (18-hour) simple moving average:
  buy **50%** of total holdings, trailing stop **5%** from the peak, hard stop
  **2%** below entry.
- **SCOUT leg** — price 1% below its 24-bar (6-hour) simple moving average:
  buy **25%** of total holdings, trailing stop **3%** from the peak, hard stop
  **2%** below entry.
- A scout position may add the core leg (another 50% of holdings) if the price
  later dips 2% below the 72-bar average while the scout leg is still held.

A position exits on its trailing stop or its hard stop, whichever fires first, and
sells 100% of the position. No shorting, no leverage, no averaging down blindly:
at most one pending order per asset, and a new buy is only issued when the BTC
balance (less other pending buys) can pay for it. Orders fill at the next
candle's open, so every signal is a persistent moving-average condition, never a
one-candle spike.

## Why this shape

Observed from the dev window (Dec 1–4, 288 fifteen-minute candles), not assumed:

- The window is flat for two days, then alts-vs-BTC rally ~+9–10% in the last
  day. Few-trade dip-buying captures the rally; grinding 15-minute momentum
  churns the 0.3% fee per trade and whipsaws (the house momentum baseline
  scores ~0.62 in local replay of the same window).
- The dev leaderboard top (score ~1.0815) is a dip-buy + confirmed-trend
  follower with 8 trades; the runner-up is a mean-reversion dip buyer with 7
  trades. Nobody wins by trading often.
- **Walk-forward validation** (tune on one half, check on the other — never tuned
  on the full window in one shot): the core leg alone scores 1.080 on the full
  dev window with 2 trades and stays flat (score 1.000, zero trades) on the
  flat first half; the two-leg version scores 1.074 with 5 trades. On a
  time-reversed (steadily declining) window the same bot scores 0.991 — it
  roughly holds its BTC instead of chasing a falling knife, because a 2% dip
  below an 18-hour average is rare and each leg is capped by its stop.
- **Nothing here is fitted to individual bars.** Every threshold is a round
  number, neighbours in the parameter grid score within a few tenths of a
  percent, and the bot holds BTC (score ~1.0) whenever no dip signal fires.
  The final window is unseen, so the entry is a rule-based bot, not a
  lookup table over the dev bars.

## Local results (exact-integer replay of the dev dataset)

- Score **1.0744** (final BTC 1.1043, worst drawdown 2.70%, 5 filled trades).
- First half (flat): score 0.998, 1 trade. Second half (rally): score 1.082.
- Time-reversed (declining) window: score 0.991 — downside is bounded by the
  stops; the bot does not bleed.

## Implementation notes

- Python 3.13, standard library only. Reads JSON candle lines on stdin, writes
  one JSON decision per line on stdout, flushed immediately.
- All prices are handled as exact integers (pBTC strings); the bot tracks its
  own BTC balance and positions with the same integer rules the engine uses
  (0.3% fee, floor division), so the total holdings E it sizes against matches
  the engine's E at each line.
- A pending order is settled only when the asset's next line closes exactly 15
  minutes after the decision; otherwise it was rejected and nothing changed.
- Fully deterministic: no randomness, no clock, no network. Two runs give the
  same decisions on every line.
