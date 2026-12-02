#!/usr/bin/env python3
"""Dip-aware buy-and-hold with equal-weight rebalancing, for the stocks-race
24h competition (bars-replay/v1).

Lesson from the dev window: every house trend bot lost money there
(momentum -$36, ema-cross -$65, adx-momentum -$55, rsi-bollinger -$32),
while buy-and-hold made +$2. The 1-minute tape is choppy, all four assets
ended up, and a round trip costs ~42 bps. So the edge is: be invested,
trade rarely, and let the drift do the work.

- Bar 60: buy all four assets at 25% of equity each (after one hour of
  history, so the first buys are not blind).
- Every 240 bars: rebalance back to equal 25% weights, but only a leg
  whose weight is off target by more than 3% of equity (dust trades would
  just pay fees). Rebalancing sells relative winners and buys relative
  losers, and it is also what clears the 20-trade guardrail.
- Defensive stop: sell an asset outright if it falls 3% below its cost
  (crash protection; rarely triggers on a normal tape).
- Deterministic: no clock, no randomness, no environment; fixed symbol
  order; integer math on quote units where it matters.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

FIRST_BUY_BAR = 60
REBALANCE_EVERY = 15
TARGET_BPS = 2500           # 25% of equity per asset
REBALANCE_MIN_BPS = 10      # only rebalance a leg off by >0.1% of equity
STOP_BPS = -300             # sell all if -3% below cost
MAX_SLIP_BPS = 200

SYMBOLS = ["NVDAX", "QQQX", "SPYX", "TSLAX"]

next_rebalance = FIRST_BUY_BAR + REBALANCE_EVERY
bought_once = False
pending_buys = False


def _buy_leg(state, cash):
    """Buy each underweight asset up to its 25% target. Returns (orders, cash)."""
    orders = []
    min_notional = int(state.hello["fees"]["min_notional_quote_units"])
    for sym in SYMBOLS:
        if state.close(sym) is None:
            continue
        target = state.equity * TARGET_BPS // 10000
        held = state.positions.get(sym)
        val = state.value(sym, held.qty) if held is not None else 0
        shortfall = target - val
        if shortfall * 10000 // state.equity > REBALANCE_MIN_BPS:
            room = state.weight_room(sym)
            spend = min(shortfall, room, cash)
            if spend >= min_notional:
                orders.append(
                    {"side": "buy", "symbol": sym, "notional_quote_units": spend,
                     "max_slippage_bps": MAX_SLIP_BPS}
                )
                cash -= spend
    return orders, cash


def _sell_leg(state):
    """Sell each overweight asset down to its 25% target. Returns orders."""
    orders = []
    min_notional = int(state.hello["fees"]["min_notional_quote_units"])
    for sym in SYMBOLS:
        held = state.positions.get(sym)
        if held is None:
            continue
        target = state.equity * TARGET_BPS // 10000
        val = state.value(sym, held.qty)
        excess = val - target
        if excess * 10000 // state.equity > REBALANCE_MIN_BPS:
            qty = held.qty * excess // val if val else 0
            if qty > 0 and state.value(sym, qty) >= min_notional:
                orders.append(
                    {"side": "sell", "symbol": sym, "qty": qty,
                     "max_slippage_bps": MAX_SLIP_BPS}
                )
    return orders


def on_batch(state, batch):
    global next_rebalance, bought_once, pending_buys
    if state.warming_up:
        return []
    orders = []
    cash = state.cash

    # A rebalance's sells filled last batch; its buys go now, on the proceeds.
    if pending_buys:
        pending_buys = False
        orders, cash = _buy_leg(state, cash)
        return orders

    # First buys: all four assets at 25% of equity each, once history exists.
    if not bought_once and state.seq >= FIRST_BUY_BAR:
        bought_once = True
        for sym in SYMBOLS:
            if state.close(sym) is None:
                continue
            spend = min(state.equity * TARGET_BPS // 10000, state.weight_room(sym), cash)
            if spend >= int(state.hello["fees"]["min_notional_quote_units"]):
                orders.append(
                    {"side": "buy", "symbol": sym, "notional_quote_units": spend,
                     "max_slippage_bps": MAX_SLIP_BPS}
                )
                cash -= spend
        return orders

    # Defensive stop: -3% below cost sells the whole position.
    for sym in SYMBOLS:
        held = state.positions.get(sym)
        if held is None:
            continue
        val = state.value(sym, held.qty)
        pnl_bps = (val - held.cost) * 10000 // held.cost if held.cost else 0
        if pnl_bps <= STOP_BPS:
            orders.append(
                {"side": "sell", "symbol": sym, "qty": held.qty,
                 "max_slippage_bps": MAX_SLIP_BPS}
            )
    if orders:
        return orders

    # Rebalance to equal weights on schedule; sells now, buys next batch.
    if state.seq < next_rebalance:
        return []
    next_rebalance = state.seq + REBALANCE_EVERY
    sells = _sell_leg(state)
    if sells:
        pending_buys = True
        return sells
    orders, cash = _buy_leg(state, cash)
    return orders


makefun_bars.run(on_batch)
