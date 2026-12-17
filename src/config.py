from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "marketing.db"
SEED = 2025
CHANNELS = ["Google Search", "Google Display", "Meta Ads", "TikTok Ads", "Email"]
