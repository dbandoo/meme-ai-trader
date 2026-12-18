import requests
from datetime import datetime, timezone

BASE = "https://api.dexscreener.com"

def _get(path):
    r = requests.get(BASE + path, timeout=15, headers={"User-Agent":"MemeAITrader/0.1"})
    r.raise_for_status()
    return r.json()

def discover_solana_tokens():
    # Candidate sources only; discovery is not an endorsement or a safety check.
    candidates = {}
    for path in ("/token-profiles/latest/v1", "/token-boosts/latest/v1"):
        try:
            rows = _get(path)
            for row in rows if isinstance(rows, list) else []:
                if row.get("chainId") == "solana" and row.get("tokenAddress"):
                    candidates[row["tokenAddress"]] = True
        except requests.RequestException as exc:
            print(f"[data] Discovery endpoint warning: {exc}")
    return list(candidates)[:40]

def get_token_pairs(address):
    try:
        rows = _get(f"/token-pairs/v1/solana/{address}")
        return [p for p in rows if p.get("chainId") == "solana"]
    except requests.RequestException as exc:
        print(f"[data] Pair lookup warning: {exc}")
        return []

def age_minutes(pair):
    created = pair.get("pairCreatedAt")
    if not created:
        return None
    return max(0, (datetime.now(timezone.utc).timestamp()*1000 - created)/60000)
