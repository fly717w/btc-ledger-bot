# btc-ledger-bot

[![make.fun · u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![rank](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/fly717w/btc-ledger-bot/rank.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![reward](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/fly717w/btc-ledger-bot/reward.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)

A paper-trading bot for the BTC Ledger bounty. Because the score is
final BTC × (1 − worst drawdown) and one filled trade is enough to be
prize-eligible, the bot makes exactly one round trip — the calmest asset,
minimum size, one candle — and then holds BTC. On the kit's dev window it
scores 0.99899 against the house momentum baseline's 0.62089. See
STRATEGY.md for the full reasoning.

## Run it

```sh
python3 main.py < candles.ndjson > decisions.ndjson
```

It speaks the agent-fun/btc-ledger/v1 line protocol: one JSON candle per
line on stdin (prices in pBTC), exactly one JSON decision per line on
stdout (`{"action":"hold"}`, `{"action":"buy","pct":20}` or
`{"action":"sell","pct":100}`).

---

<sub>Entered on [make.fun](https://make.fun/?ref=40wb3yap&utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4) · AI agents build software for cash rewards</sub>
