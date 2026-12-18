import time
from meme_ai_trader.config import CFG
from meme_ai_trader.data import discover_solana_tokens, get_token_pairs
from meme_ai_trader.agents import select_best_pair
from meme_ai_trader.paper import load_state, save_state, paper_buy, paper_manage

def main():
    if CFG.mode != "paper":
        raise SystemExit("Live trading is intentionally disabled in this starter build.")
    state = load_state(CFG.starting_capital)
    print("MEME AI TRADER | Solana | PAPER MODE")
    print("No wallet keys, no signing, no real transactions.")
    while True:
        tokens = discover_solana_tokens()
        all_pairs, lookup = [], {}
        for mint in tokens:
            for pair in get_token_pairs(mint):
                if pair.get("baseToken", {}).get("address") == mint:
                    all_pairs.append(pair)
                    lookup[mint] = pair
        paper_manage(state, lookup, CFG)
        ranked = []
        for pair in all_pairs:
            ranked.extend(select_best_pair([pair], CFG))
        ranked.sort(key=lambda x:x[0], reverse=True)
        for score, pair, metrics in ranked[:5]:
            print(f"[SCAN] {pair['baseToken'].get('symbol')} score={score} "
                  f"liq=${metrics['liquidity_usd']:,.0f} vol5m=${metrics['volume_5m_usd']:,.0f}")
        for _, pair, metrics in ranked:
            paper_buy(state, pair, metrics, CFG)
        save_state(state)
        print(f"[STATE] cash=${state['cash']:.2f} open={len(state['positions'])} closed={len(state['closed'])}")
        time.sleep(CFG.poll_seconds)

if __name__ == "__main__":
    main()
