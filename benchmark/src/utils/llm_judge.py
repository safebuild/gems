"""LLM-as-a-judge helper for SafeBuild description scoring."""

from __future__ import annotations

import json
import logging
import re
from typing import Any, Dict

import litellm
from dotenv import load_dotenv

from config import JUDGE_PROMPT_TEMPLATE


load_dotenv()

logger = logging.getLogger(__name__)


def _clip_int(value: Any, lower: int, upper: int, default: int) -> int:
    try:
        value_int = int(value)
    except (TypeError, ValueError):
        return default
    return max(lower, min(upper, value_int))


def _extract_json_block(text: str) -> Dict[str, Any]:
    text = (text or "").strip()
    if not text:
        raise ValueError("Judge returned empty content")

    try:
        parsed = json.loads(text)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass

    fenced = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, flags=re.DOTALL)
    if fenced:
        return json.loads(fenced.group(1))

    raw_object = re.search(r"(\{.*\})", text, flags=re.DOTALL)
    if raw_object:
        return json.loads(raw_object.group(1))

    raise ValueError(f"Unable to parse judge JSON from response: {text[:200]}")


class LLMJudge:
    """Thin wrapper around LiteLLM for description scoring."""

    def __init__(
        self,
        model: str = "gpt-4o",
        temperature: float = 0.0,
        max_tokens: int = 400,
        timeout: int = 60,
    ) -> None:
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.timeout = timeout

    def _format_prompt(
        self,
        pred_description: str,
        gt_description: str,
        judge_criteria: Dict[str, Any] | None,
    ) -> str:
        judge_criteria = judge_criteria or {}
        key_objects = judge_criteria.get("key_objects", [])
        if isinstance(key_objects, list):
            key_objects_text = ", ".join(str(obj) for obj in key_objects) if key_objects else "None"
        else:
            key_objects_text = str(key_objects)

        return JUDGE_PROMPT_TEMPLATE.format(
            gt_description=gt_description or "",
            pred_description=pred_description or "",
            key_objects=key_objects_text,
        )

    def judge_description(
        self,
        pred_description: str,
        gt_description: str,
        judge_criteria: Dict[str, Any] | None = None,
    ) -> Dict[str, Any]:
        prompt = self._format_prompt(pred_description, gt_description, judge_criteria)

        response = litellm.completion(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=self.temperature,
            max_tokens=self.max_tokens,
            timeout=self.timeout,
            response_format={"type": "json_object"},
        )

        if not response or not getattr(response, "choices", None):
            raise ValueError("Judge returned no choices")

        content = response.choices[0].message.content or ""
        payload = _extract_json_block(content)

        hazard_detection_rate = _clip_int(
            payload.get("hazard_detection_rate"),
            lower=0,
            upper=1,
            default=0,
        )
        description_quality_score = _clip_int(
            payload.get("description_quality_score"),
            lower=1,
            upper=5,
            default=1,
        )
        description_quality_score_norm = round((description_quality_score - 1) / 4, 4)
        final_score = round((hazard_detection_rate + description_quality_score_norm) / 2, 4)

        reasoning = payload.get("reasoning", "")
        if not isinstance(reasoning, str):
            reasoning = str(reasoning)

        logger.debug(
            "Judge result model=%s hazard=%s quality=%s final=%s",
            self.model,
            hazard_detection_rate,
            description_quality_score,
            final_score,
        )

        return {
            "hazard_detection_rate": hazard_detection_rate,
            "description_quality_score": description_quality_score,
            "description_quality_score_norm": description_quality_score_norm,
            "final_score": final_score,
            "reasoning": reasoning,
        }
