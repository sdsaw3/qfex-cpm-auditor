#!/usr/bin/env python3
"""Open-source QFEX round-trip CPM calculator (zero external dependencies).

Supports both JSONL (one JSON object per line) and CSV input (--csv) with fields:
  symbol (optional, defaults to "DEFAULT"), side ("BUY" or "SELL"), price, qty, fee_usd (optional, default 0).

Computes per-symbol and total:
  - completed flat-to-flat round-trips (handling position flips cleanly without losing closed portions)
  - price_cpm = -Sum(price_pnl) / Sum(notional_volume) * 1,000,000  (None if 0 completed rounds)
  - fee_cpm   =  Sum(fee_usd)   / Sum(notional_volume) * 1,000,000  (None if 0 completed rounds)
  - all_in_cpm = price_cpm + fee_cpm
"""
import argparse
import csv
import json
import sys
from collections import defaultdict


def _parse_side(raw) -> float:
    s = str(raw or "").strip().upper()
    if s == "BUY":
        return 1.0
    if s == "SELL":
        return -1.0
    raise ValueError(f"Unsupported side {raw!r}; expected 'BUY' or 'SELL'")


def calc_cpm(fills):
    state = defaultdict(lambda: {"pos": 0.0, "vol": 0.0, "cash": 0.0, "fee": 0.0})
    done = defaultdict(lambda: {"rounds": 0, "vol": 0.0, "pnl": 0.0, "fee": 0.0})

    def _apply_chunk(sym: str, s: float, px: float, qty: float, fee: float):
        st = state[sym]
        notional = px * qty
        st["pos"] = round(st["pos"] + s * qty, 10)
        st["vol"] += notional
        st["cash"] += -s * notional
        st["fee"] += fee
        if abs(st["pos"]) < 1e-9 and st["vol"] > 0:
            d = done[sym]
            d["rounds"] += 1
            d["vol"] += st["vol"]
            d["pnl"] += st["cash"]
            d["fee"] += st["fee"]
            st["pos"] = st["vol"] = st["cash"] = st["fee"] = 0.0

    for row in fills:
        sym = str(row.get("symbol") or "DEFAULT").strip() or "DEFAULT"
        s = _parse_side(row.get("side"))
        px = float(row["price"])
        qty = float(row["qty"])
        fee = float(row.get("fee_usd") or 0.0)
        if px <= 0 or qty <= 0:
            raise ValueError(f"Invalid price/qty in fill: {row}")

        cur_pos = state[sym]["pos"]
        # Position flip (e.g., long +1.0 -> SELL 1.5 -> short -0.5): split into closing + opening legs
        if cur_pos != 0.0 and (cur_pos * s < 0) and qty > abs(cur_pos) + 1e-9:
            close_qty = abs(cur_pos)
            open_qty = round(qty - close_qty, 10)
            close_fee = fee * (close_qty / qty)
            open_fee = fee - close_fee
            _apply_chunk(sym, s, px, close_qty, close_fee)
            _apply_chunk(sym, s, px, open_qty, open_fee)
        else:
            _apply_chunk(sym, s, px, qty, fee)

    def _fmt(d):
        if d["rounds"] == 0 or d["vol"] <= 0:
            return {"rounds": 0, "volume_usd": 0.0, "price_cpm": None, "fee_cpm": None, "all_in_cpm": None}
        price_cpm = -d["pnl"] / d["vol"] * 1e6
        fee_cpm = d["fee"] / d["vol"] * 1e6
        return {
            "rounds": d["rounds"],
            "volume_usd": round(d["vol"], 2),
            "price_cpm": round(price_cpm, 2) + 0.0,
            "fee_cpm": round(fee_cpm, 2) + 0.0,
            "all_in_cpm": round(price_cpm + fee_cpm, 2) + 0.0,
        }

    tot = {"rounds": 0, "vol": 0.0, "pnl": 0.0, "fee": 0.0}
    by_symbol = {}
    for sym in sorted(set(state) | set(done)):
        d = done[sym]
        by_symbol[sym] = _fmt(d)
        tot["rounds"] += d["rounds"]
        tot["vol"] += d["vol"]
        tot["pnl"] += d["pnl"]
        tot["fee"] += d["fee"]

    return {"total": _fmt(tot), "by_symbol": by_symbol}


def main():
    ap = argparse.ArgumentParser(description="Compute flat-to-flat QFEX round-trip CPM from JSONL or CSV fills.")
    ap.add_argument("--csv", action="store_true", help="Read CSV with header (symbol,side,price,qty,fee_usd) from stdin")
    args = ap.parse_args()
    if args.csv:
        rows = list(csv.DictReader(sys.stdin))
    else:
        rows = [json.loads(line) for line in sys.stdin if line.strip()]
    print(json.dumps(calc_cpm(rows), indent=2))


if __name__ == "__main__":
    main()
