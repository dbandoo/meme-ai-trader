import json, os, time
from datetime import datetime, timezone

STATE_FILE = "paper_state.json"

def load_state(capital):
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE) as f: return json.load(f)
    return {"cash": capital, "positions": {}, "closed": [], "day_start_equity": capital,
            "day": datetime.now(timezone.utc).date().isoformat()}

def save_state(s):
    with open(STATE_FILE, "w") as f: json.dump(s, f, indent=2)

def equity(state, prices):
    return state["cash"] + sum(pos["qty"] * prices.get(mint, pos["last_price"])
                               for mint, pos in state["positions"].items())

def paper_buy(state, pair, metrics, cfg):
    mint = pair["baseToken"]["address"]
    if mint in state["positions"] or len(state["positions"]) >= cfg.max_open_positions:
        return False
    price = float(pair.get("priceUsd") or 0)
    if price <= 0: return False
    amount = min(state["cash"], cfg.starting_capital * cfg.max_position_pct)
    if amount <= 0: return False
    # Conservative paper fee/slippage reserve; not a live execution estimate.
    spend = amount * 0.99
    state["cash"] -= amount
    state["positions"][mint] = {
        "symbol": pair["baseToken"].get("symbol", "UNKNOWN"),
        "name": pair["baseToken"].get("name", ""),
        "qty": spend / price, "entry_price": price, "last_price": price,
        "peak_price": price, "opened_at": time.time(), "cost": amount,
        "score": metrics["score"], "pair_url": pair.get("url")
    }
    print(f"[PAPER BUY] {mint} ${amount:.2f} score={metrics['score']}")
    return True

def paper_manage(state, pair_lookup, cfg):
    for mint, pos in list(state["positions"].items()):
        pair = pair_lookup.get(mint)
        if not pair or not pair.get("priceUsd"): continue
        price = float(pair["priceUsd"])
        pos["last_price"] = price
        pos["peak_price"] = max(pos["peak_price"], price)
        pnl = price / pos["entry_price"] - 1
        trail = price / pos["peak_price"] - 1
        age = (time.time() - pos["opened_at"]) / 60
        reason = None
        if pnl <= -cfg.stop_loss_pct: reason = "stop_loss"
        elif trail <= -cfg.trailing_stop_pct and pos["peak_price"] > pos["entry_price"]: reason = "trailing_stop"
        elif age >= cfg.max_hold_minutes: reason = "time_limit"
        if reason:
            proceeds = pos["qty"] * price * 0.99
            state["cash"] += proceeds
            state["closed"].append({"mint":mint,"symbol":pos["symbol"],"reason":reason,
                                    "pnl_pct":pnl*100,"proceeds":proceeds,"closed_at":time.time()})
            print(f"[PAPER SELL] {pos['symbol']} reason={reason} pnl={pnl*100:.2f}%")
            del state["positions"][mint]
