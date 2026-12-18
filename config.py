import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Config:
    mode: str = os.getenv("MODE", "paper").lower()
    starting_capital: float = float(os.getenv("STARTING_CAPITAL_USD", "100"))
    max_position_pct: float = float(os.getenv("MAX_POSITION_PCT", "0.05"))
    max_open_positions: int = int(os.getenv("MAX_OPEN_POSITIONS", "3"))
    max_daily_loss_pct: float = float(os.getenv("MAX_DAILY_LOSS_PCT", "0.05"))
    min_liquidity: float = float(os.getenv("MIN_LIQUIDITY_USD", "20000"))
    min_volume_5m: float = float(os.getenv("MIN_VOLUME_5M_USD", "5000"))
    min_volume_1h: float = float(os.getenv("MIN_VOLUME_1H_USD", "20000"))
    min_age_minutes: int = int(os.getenv("MIN_TOKEN_AGE_MINUTES", "30"))
    max_age_days: int = int(os.getenv("MAX_TOKEN_AGE_DAYS", "30"))
    min_score: int = int(os.getenv("MIN_SCORE", "70"))
    poll_seconds: int = int(os.getenv("POLL_SECONDS", "60"))
    stop_loss_pct: float = float(os.getenv("STOP_LOSS_PCT", "0.20"))
    trailing_stop_pct: float = float(os.getenv("TRAILING_STOP_PCT", "0.30"))
    max_hold_minutes: int = int(os.getenv("MAX_HOLD_MINUTES", "85"))
    slippage_bps: int = int(os.getenv("SLIPPAGE_BPS", "100"))

CFG = Config()
