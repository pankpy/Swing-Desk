import os
from dataclasses import dataclass
from datetime import time, timedelta, timezone

from dotenv import load_dotenv

load_dotenv()

# India has no daylight saving, so a fixed offset is exact.
IST = timezone(timedelta(hours=5, minutes=30))


@dataclass(frozen=True)
class Settings:
    history_period: str = "3y"
    # NSE closes at 15:30 IST; the margin allows for Yahoo's delayed quotes.
    session_final_at: time = time(15, 45)
    # Longer gaps than a holiday weekend mean the data is probably stale.
    stale_after_days: int = 5
    groq_api_key: str | None = os.getenv("GROQ_API_KEY")
    groq_model: str = "openai/gpt-oss-120b"


settings = Settings()
