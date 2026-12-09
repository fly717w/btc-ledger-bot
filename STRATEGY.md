# Strategy

## The scoring insight

The score is `final BTC x (1 - worst drawdown)`, and an entry only needs **one
filled trade** to be prize-eligible. Every trade costs a 0.3% fee on both sides
and every open position risks widening the worst drawdown, which multiplies
against the *whole* final balance. In this formula, trading is expensive and
drawdown is brutal: the house momentum baseline (440 trades on the dev window)
kept only 0.788 BTC with a 21.2% drawdown, scoring 0.621.

## What this bot does

1. **Watch.** For the first 80 candles per asset it only records step returns.
2. **One round trip.** Once an asset is the calmest in the universe — lowest
   mean absolute step return overall *and* over the recent 16-step window — it
   buys the minimum size (20% of holdings) and sells 100% on the very next
   candle. The position is open for exactly one 15-minute interval, the
   shortest the fill mechanics allow. If no asset qualifies by line 320, it
   forces the trade on the current asset so eligibility is never missed.
3. **Hold BTC.** After the round trip it never trades again.

## Dev-window results (kit's grade-local, frozen Dec 1–4 data)

| Bot | Score | Final BTC | Worst drawdown | Trades |
|---|---|---|---|---|
| This bot | **0.99899** | 0.99964 | 0.065% | 2 |
| Defensive trend variant | 0.96825 | 0.99312 | 2.50% | 53 |
| House momentum baseline | 0.62089 | 0.78797 | 21.20% | 440 |
| Hold (ineligible, no trades) | 1.00000 | 1.00000 | 0% | 0 |

## Why it should travel to the final window

The final window is seven days of 15-minute candles across 14 assets. Most of
the field runs momentum-style bots that pay the fee hundreds of times and eat
whatever drawdown the week contains. This bot's score is almost independent of
the week's direction: it keeps ~99.9% of its BTC in flat, bear and choppy
windows alike, and only a strong, low-drawdown bull run by an active bot can
beat it — a combination that also has to outrun thousands of similar bots to
reach the top 3. With more assets to choose from, the calmest-asset pick only
gets calmer.
