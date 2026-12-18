from .data import age_minutes

def evaluate_pair(pair, cfg):
    """Explainable rule-based agents. No claim of predictive AI."""
    liq = (pair.get("liquidity") or {}).get("usd") or 0
    vol = pair.get("volume") or {}
    v5, v1 = vol.get("m5") or 0, vol.get("h1") or 0
    tx = pair.get("txns") or {}
    t5 = tx.get("m5") or {}
    buys, sells = t5.get("buys") or 0, t5.get("sells") or 0
    change = (pair.get("priceChange") or {}).get("m5") or 0
    age = age_minutes(pair)

    checks = {
        "liquidity": liq >= cfg.min_liquidity,
        "volume_5m": v5 >= cfg.min_volume_5m,
        "volume_1h": v1 >= cfg.min_volume_1h,
        "age": age is not None and cfg.min_age_minutes <= age <= cfg.max_age_days*1440,
        "buy_pressure": buys + sells > 0 and buys > sells,
        "not_extreme_pump": change < 35,
    }
    # Weighted, transparent score. Missing/failed safety data never becomes a pass.
    score = 0
    score += 25 if checks["liquidity"] else 0
    score += 20 if checks["volume_5m"] else 0
    score += 15 if checks["volume_1h"] else 0
    score += 15 if checks["age"] else 0
    score += 15 if checks["buy_pressure"] else 0
    score += 10 if checks["not_extreme_pump"] else 0
    eligible = all(checks.values()) and score >= cfg.min_score
    return {
        "score": score, "eligible": eligible, "checks": checks,
        "liquidity_usd": liq, "volume_5m_usd": v5, "volume_1h_usd": v1,
        "buys_5m": buys, "sells_5m": sells, "price_change_5m_pct": change,
        "age_minutes": age,
    }

def select_best_pair(pairs, cfg):
    evaluated = []
    for p in pairs:
        metrics = evaluate_pair(p, cfg)
        if metrics["eligible"] and p.get("priceUsd"):
            evaluated.append((metrics["score"], p, metrics))
    evaluated.sort(key=lambda x: x[0], reverse=True)
    return evaluated
