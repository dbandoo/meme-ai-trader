# MEME AI TRADER — Solana starter

A transparent, rule-based **paper-trading prototype** for Solana meme-token discovery.
It does not promise returns and is not the same product as the video.

## Safety defaults
- Paper mode only. Live trading is deliberately disabled.
- No wallet seed phrase/private key is requested or stored.
- $100 is a reference starting balance, not money deposited anywhere.
- The scanner uses public DexScreener discovery and pair endpoints.
- Liquidity/volume filters are not a complete token-security audit. This prototype does **not** certify mint/freeze authority, holder concentration, honeypot behavior, LP lock/burn, or malicious program risks.
- Paper fills are approximations and do not model real pool depth, failed transactions, MEV, priority fees, taxes, or realistic slippage. Results are not evidence of profitability.

## Run locally
Requires Python 3.11+.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
cp .env.example .env
python main.py
```

Stop with Ctrl+C. State is saved in `paper_state.json`.

## Initial strategy
The initial filters are deliberately conservative: liquidity, 5m/1h volume, pool age, positive buy pressure and a cap on extreme 5m price jumps. A score is printed with each candidate. The starter uses:
- 5% of the $100 reference capital per position
- Maximum 3 open positions
- 20% hard stop, 30% trailing drawdown from peak, 85-minute time limit

These are prototype settings, not optimized parameters. The trailing stop is intentionally wide and should be tested. The video’s displayed settings are not independently verified.

## Next engineering milestones
1. Add robust token risk checks (mint/freeze authority, holder concentration, LP status, honeypot simulation).
2. Store ticks and trades in SQLite; replay historical candles and avoid look-ahead bias.
3. Add walk-forward tests, fees, slippage and drawdown reports.
4. Add a read-only dashboard and Telegram alerts.
5. Only after extensive paper validation, design a separately gated live module using Jupiter Swap API v2. Any live wallet should be a dedicated wallet with a small capped balance; never paste a seed phrase into chat or commit it to files.

## API notes
Jupiter Swap API v2 currently documents `/swap/v2/order` and `/swap/v2/execute`; this project does not call either endpoint or execute transactions. See https://developers.jup.ag/docs/swap
DexScreener API docs: https://docs.dexscreener.com/api/reference
