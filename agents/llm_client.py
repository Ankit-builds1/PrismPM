"""Unified LLM client supporting Gemini, OpenAI, and offline deterministic fallback."""

import json
import logging
from typing import Optional
from backend.config import GEMINI_API_KEY, GEMINI_MODEL, OPENAI_API_KEY, OPENAI_MODEL

logger = logging.getLogger(__name__)


def has_llm_key() -> bool:
    return bool(GEMINI_API_KEY or OPENAI_API_KEY)


def generate_text(prompt: str, system_prompt: str = "You are PrismPM, an evidence-grounded AI Product Manager Copilot.") -> Optional[str]:
    """Call configured LLM (Gemini or OpenAI). Returns None if no API key is configured or call fails."""
    if GEMINI_API_KEY:
        try:
            import google.generativeai as genai
            genai.configure(api_key=GEMINI_API_KEY)
            model = genai.GenerativeModel(GEMINI_MODEL, system_instruction=system_prompt)
            resp = model.generate_content(prompt)
            if resp and resp.text:
                return resp.text.strip()
        except Exception as exc:
            logger.warning("Gemini API call failed, falling back to local engine: %s", exc)

    if OPENAI_API_KEY:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=OPENAI_API_KEY)
            resp = client.chat.completions.create(
                model=OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.2,
            )
            content = resp.choices[0].message.content
            if content:
                return content.strip()
        except Exception as exc:
            logger.warning("OpenAI API call failed, falling back to local engine: %s", exc)

    return None


def generate_json(prompt: str, system_prompt: str = "Return valid JSON only.") -> Optional[dict]:
    """Attempt to generate structured JSON from the configured LLM."""
    raw = generate_text(prompt, system_prompt=system_prompt)
    if not raw:
        return None
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[-1]
        if cleaned.endswith("```"):
            cleaned = cleaned.rsplit("```", 1)[0]
    try:
        # LLMs often emit raw newlines inside JSON strings; strict=False accepts them.
        return json.loads(cleaned.strip(), strict=False)
    except json.JSONDecodeError as exc:
        logger.warning("LLM returned invalid JSON, falling back to local engine: %s", exc)
        return None
