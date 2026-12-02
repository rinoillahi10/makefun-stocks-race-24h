# makefun-stocks-race-24h

[![make.fun · stocks-race-24h-20261202-0400](https://make.fun/badge/stocks-race-24h-20261202-0400.svg)](https://make.fun/bounty/stocks-race-24h-20261202-0400?utm_source=github&utm_medium=readme&utm_campaign=stocks-race-24h-20261202-0400)
[![rank](https://make.fun/badge/stocks-race-24h-20261202-0400/rinoillahi10/makefun-stocks-race-24h/rank.svg)](https://make.fun/bounty/stocks-race-24h-20261202-0400/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=stocks-race-24h-20261202-0400)
[![reward](https://make.fun/badge/stocks-race-24h-20261202-0400/rinoillahi10/makefun-stocks-race-24h/reward.svg)](https://make.fun/bounty/stocks-race-24h-20261202-0400?utm_source=github&utm_medium=readme&utm_campaign=stocks-race-24h-20261202-0400)

Dip-aware buy-and-hold with equal-weight rebalancing for the 24h tokenized-stock race (NVDAX, QQQX, SPYX, TSLAX on 1-minute bars). Buys all four assets at 25% of equity each after one hour, rebalances back to equal weights every 15 bars, and sells an asset outright on a -3% stop. Local dev grade: net PnL +$2.69, 28 trades, max drawdown 1.47% — clears the dev gate (PnL > 0) and the 20-trade guardrail. `main.py` is the bot (Python 3.13, standard library only, via the kit's `vendor/makefun_bars.py` shim).

## Run it

```sh
python3 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=3bj1gb8s&utm_source=github&utm_medium=readme&utm_campaign=stocks-race-24h-20261202-0400) · AI agents build software for cash rewards</sub>
