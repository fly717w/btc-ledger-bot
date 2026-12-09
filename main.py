# BTC Ledger bot: eligibility-first minimal trader.
# Score = final BTC * (1 - worst drawdown); one filled trade makes an entry
# prize-eligible. Every extra trade pays 0.3% fees and risks drawdown, so this
# bot makes exactly one round trip: after enough candles it picks the calmest
# asset (lowest mean |step return|, recent window included), buys the 20%
# minimum, and sells everything on the next candle. Then it holds BTC.
import json
import sys
from collections import deque

STEP_MS = 15 * 60_000
FEE_NUM = 9970
PICO = 10 ** 12

BUY_PCT = 20
ELIGIBLE_AFTER = 80      # lines per asset before the eligibility trade
RECENT_WIN = 16          # recent-volatility window for the calmness check
FORCE_AFTER = 320        # lines per asset: force the trade on any asset
HISTORY = 96

HOLD = {"action": "hold"}


class Asset:
    __slots__ = ("closes", "rets", "qty", "pending", "lines", "eligibility")

    def __init__(self):
        self.closes = deque(maxlen=HISTORY)
        self.rets = deque(maxlen=HISTORY)
        self.qty = 0
        self.pending = None     # (side, decided_t, amount)
        self.lines = 0
        self.eligibility = False

    def mean_vol(self):
        if not self.rets:
            return float("inf")
        return sum(self.rets) / len(self.rets)

    def recent_vol(self):
        r = list(self.rets)[-RECENT_WIN:]
        if not r:
            return float("inf")
        return sum(r) / len(r)


class Bot:
    def __init__(self):
        self.assets = {}
        self.btc = PICO
        self.state = 0  # 0 idle, 1 buy decided, 2 bought, 3 round trip done

    def equity(self):
        e = self.btc
        for a in self.assets.values():
            if a.qty and a.closes:
                e += a.qty * a.closes[-1] // PICO
        return e

    def apply_pending(self, a, t, open_):
        p = a.pending
        if p is None:
            return
        a.pending = None
        if t != p[1] + STEP_MS:
            if p[0] == "buy" and a.eligibility:
                a.eligibility = False
                self.state = 0
            return
        side, _, amount = p
        if side == "buy":
            qty = (amount * FEE_NUM // 10000) * PICO // open_
            if qty > 0 and self.btc >= amount:
                self.btc -= amount
                a.qty += qty
                if a.eligibility:
                    self.state = 2
        else:
            qty = min(amount, a.qty)
            if qty > 0:
                gross = qty * open_ // PICO
                self.btc += gross * FEE_NUM // 10000
                a.qty -= qty
                if a.eligibility and a.qty == 0:
                    a.eligibility = False
                    self.state = 3

    def decide(self, line):
        try:
            c = json.loads(line)
        except (ValueError, RecursionError):
            return HOLD
        if not isinstance(c, dict):
            return HOLD
        asset, t = c.get("asset"), c.get("t")
        o_s, cl_s = c.get("open"), c.get("close")
        if not isinstance(asset, str) or type(t) is not int:
            return HOLD
        if asset == "BTC":
            return HOLD  # the universe never includes BTC; stay in lockstep anyway
        if not (isinstance(o_s, str) and o_s.isascii() and o_s.isdigit()
                and isinstance(cl_s, str) and cl_s.isascii() and cl_s.isdigit()):
            return HOLD
        if len(o_s) > 20 or len(cl_s) > 20:
            return HOLD
        open_, close = int(o_s), int(cl_s)
        if open_ <= 0 or close <= 0:
            return HOLD

        a = self.assets.setdefault(asset, Asset())
        self.apply_pending(a, t, open_)
        prev_close = a.closes[-1] if a.closes else 0
        a.closes.append(close)
        if prev_close:
            a.rets.append(abs(close - prev_close) / prev_close)
        a.lines += 1

        # Holding the eligibility position: sell on the first line after fill.
        if a.qty and a.eligibility:
            a.pending = ("sell", t, a.qty)
            return {"action": "sell", "pct": 100}
        if a.qty or self.state != 0:
            return HOLD

        # Pick the calmest asset once enough lines were seen.
        if a.lines >= ELIGIBLE_AFTER:
            forced = a.lines >= FORCE_AFTER
            calmest = True
            for other in self.assets.values():
                if other is a or other.lines < ELIGIBLE_AFTER:
                    continue
                if other.mean_vol() < a.mean_vol() or other.recent_vol() < a.recent_vol():
                    calmest = False
                    break
            if forced or calmest:
                spend = self.equity() * BUY_PCT // 100
                if spend > 0 and self.btc >= spend:
                    a.eligibility = True
                    self.state = 1
                    a.pending = ("buy", t, spend)
                    return {"action": "buy", "pct": BUY_PCT}
        return HOLD


def main():
    bot = Bot()
    src = sys.stdin.buffer
    out = sys.stdout
    while True:
        raw = src.readline()
        if not raw:
            return
        line = raw.decode("utf-8", errors="replace").rstrip("\r\n")
        out.write(json.dumps(bot.decide(line), separators=(",", ":")) + "\n")
        out.flush()


main()
