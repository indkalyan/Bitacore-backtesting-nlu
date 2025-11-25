"""
NLU/LLM service for parsing natural language prompts into structured backtest requests.
"""
import json
import re
from typing import Optional
from openai import OpenAI

from app.config import settings
from app.models.requests import BacktestRequest


# Default values when not specified in prompt
DEFAULTS = {
    "initial_date": "2024-01-01",
    "n": 50,
    "data_field": "market_capitalization",
    "calendar_rule_type": "Quarterly",
    "filter_type": "TopN",
    "weighting_type": "Equal"
}


SYSTEM_PROMPT = """You are a financial backtest configuration parser. Your job is to extract parameters from natural language prompts and convert them to a structured JSON format.

Extract the following parameters if mentioned:
1. initial_date: The start date for the backtest (format: YYYY-MM-DD)
2. n: Number of top securities to select (positive integer)
3. data_field: The data field to rank securities by (e.g., market_capitalization, volume, prices, adtv_3_month)

IMPORTANT: Respond ONLY with a valid JSON object, no other text. Use these exact keys:
{
    "initial_date": "YYYY-MM-DD" or null if not specified,
    "n": integer or null if not specified,
    "data_field": "field_name" or null if not specified
}

Examples:
- "Run a backtest starting from 2023-01-01" → {"initial_date": "2023-01-01", "n": null, "data_field": null}
- "Run a backtest using the top 50 securities based on market_capitalization" → {"initial_date": null, "n": 50, "data_field": "market_capitalization"}
- "Run a backtest starting from 2022-06-01 with the top 100 securities by volume" → {"initial_date": "2022-06-01", "n": 100, "data_field": "volume"}
- "backtest top 25 by adtv" → {"initial_date": null, "n": 25, "data_field": "adtv_3_month"}
"""


class LLMPromptParser:
    """
    Parser that uses an LLM to interpret natural language backtest prompts.
    """
    def __init__(self, api_key: str = None):
        self.api_key = api_key or settings.LLM_API_KEY
        self.model = settings.LLM_MODEL
        self.url = settings.LLM_API_URL
        self._client = None

    @property
    def client(self):
        if self._client is None:
            self._client = OpenAI(base_url=self.url, api_key=self.api_key,
    )
        return self._client

    def parse_prompt(self, prompt: str) -> BacktestRequest:
        extracted = self._call_llm(prompt)
        print(extracted)
        # Build the structured request with defaults for missing values
        request_dict = self._build_request_dict(extracted)

        # Validate and return as BacktestRequest
        return BacktestRequest(**request_dict)

    def _call_llm(self, prompt: str) -> dict:
        try:
            message = self.client.chat.completions.create(
                model=self.model,
                max_tokens=256,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt}
                ],
                # NLU Improvement: Force JSON output
                # response_format={"type": "json_object"}
            )
            response_text = message.choices[0].message.content.strip()
            print(response_text)
            return self._extract_json(response_text)

        except Exception as e:
            raise ValueError(f"Failed to parse prompt: {str(e)}")

    def _extract_json(self, text: str) -> dict:
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass

        # Try to find JSON in the response (in case of extra text)
        json_match = re.search(r'\{[^{}]*\}', text, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group())
            except json.JSONDecodeError:
                pass

        raise ValueError(f"Could not parse JSON from LLM response: {text}")

    def _build_request_dict(self, extracted: dict) -> dict:
        """
        Build a complete request dictionary with defaults for missing values.
        Args:
            extracted: Dictionary with extracted parameters (may have nulls)
        Returns:
            Complete request dictionary for BacktestRequest
        """
        # Get values with defaults
        initial_date = extracted.get("initial_date") or DEFAULTS["initial_date"]
        n = extracted.get("n") or DEFAULTS["n"]
        data_field = extracted.get("data_field") or DEFAULTS["data_field"]

        # Normalize data_field
        data_field = self._normalize_data_field(data_field)

        return {
            "calendar_rules": {
                "rule_type": DEFAULTS["calendar_rule_type"],
                "initial_date": initial_date
            },
            "portfolio_creation": {
                "filter_type": DEFAULTS["filter_type"],
                "n": n,
                "data_field": data_field
            },
            "weighting": {
                "weighting_type": DEFAULTS["weighting_type"]
            }
        }

    def _normalize_data_field(self, field: str) -> str:
        """
        Normalize data field names to match available fields.
        Args:
            field: Raw data field name from LLM
        Returns:
            Normalized field name
        """
        field = field.lower().strip()

        # Common aliases
        aliases = {
            "market_cap": "market_capitalization",
            "marketcap": "market_capitalization",
            "mkt_cap": "market_capitalization",
            "cap": "market_capitalization",
            "vol": "volume",
            "adtv": "adtv_3_month",
            "adtv_3m": "adtv_3_month",
            "price": "prices",
        }

        return aliases.get(field, field)




def get_parser() -> LLMPromptParser:
    return LLMPromptParser();
