"""Short narrative of scan results, as in Swing Desk. LangGraph and Gemini replace this later."""

import json
import logging

from app.core.config import settings
from app.schemas.scan import ScanRow

LOGGER = logging.getLogger(__name__)


class BriefUnavailableError(Exception):
    """No API key is configured."""


class BriefError(Exception):
    """The provider failed."""


class BriefService:
    def __init__(self, api_key: str | None, model: str) -> None:
        self.api_key, self.model = api_key, model

    def explain(self, rows: list[ScanRow]) -> str:
        if not self.api_key:
            raise BriefUnavailableError("Add GROQ_API_KEY to the .env file to generate a brief.")
        data = json.dumps([row.model_dump(mode="json") for row in rows])
        try:
            from groq import Groq

            completion = Groq(api_key=self.api_key).chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": (
                    "Summarize these swing scanner results in 5 concise bullets. Use only the numbers given. "
                    f"Mention missing data. Do not give financial advice: {data}"
                )}],
                temperature=0.2, max_completion_tokens=600, stream=False,
            )
        except Exception as exc:
            LOGGER.exception("Brief generation failed")
            raise BriefError from exc
        text = completion.choices[0].message.content
        if not text:
            raise BriefError("empty response")
        return text


def get_brief_service() -> BriefService:
    return BriefService(settings.groq_api_key, settings.groq_model)
