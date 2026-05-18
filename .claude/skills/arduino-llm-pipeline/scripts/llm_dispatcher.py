"""
Anthropic Claude API 호출 + 프롬프트 캐싱 + 센서별 프롬프트 라우팅.

사용 예::

    dispatcher = LLMDispatcher(sensor_type="dht22")
    analysis = dispatcher.analyze(recent_samples)
    print(analysis.diagnosis, analysis.action)
"""
from __future__ import annotations

import json
import logging
import os
from collections import deque
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Literal

import anthropic
from pydantic import BaseModel, Field, ValidationError

logger = logging.getLogger(__name__)

DEFAULT_MODEL = "claude-sonnet-4-6"
PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"

SENSOR_PROMPT_FILE: dict[str, str] = {
    "dht22": "dht_temperature.md",
    "dht11": "dht_temperature.md",
    "hcsr04": "ultrasonic.md",
    "cds": "photoresistor.md",
    "bh1750": "photoresistor.md",
    "mq2": "gas.md",
    "mq7": "gas.md",
    "mq135": "gas.md",
    "pir": "pir_motion.md",
}


class Action(BaseModel):
    actuator: str
    command: str | int | float
    duration_ms: int = 0


class Analysis(BaseModel):
    diagnosis: str
    severity: Literal["info", "success", "warn", "critical"]
    action: Action
    explanation_ko: str
    confidence: float = Field(ge=0.0, le=1.0)


@dataclass
class SampleView:
    """LLMDispatcher.analyze() 입력 항목."""
    ts_ms: int
    values: dict[str, float]


class LLMDispatcher:
    def __init__(
        self,
        sensor_type: str,
        model: str = DEFAULT_MODEL,
        max_tokens: int = 512,
        temperature: float = 0.2,
        api_key: str | None = None,
        prompts_dir: Path | None = None,
    ) -> None:
        self.sensor_type = sensor_type.lower()
        self.model = model
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.client = anthropic.Anthropic(api_key=api_key or os.environ.get("ANTHROPIC_API_KEY"))
        self.prompts_dir = prompts_dir or PROMPTS_DIR
        self.system_prompt = self._load_system_prompt()

    def _load_system_prompt(self) -> str:
        filename = SENSOR_PROMPT_FILE.get(self.sensor_type)
        if filename is None:
            raise ValueError(
                f"센서 '{self.sensor_type}' 에 매핑된 프롬프트가 없습니다. "
                f"prompts/ 디렉토리에 파일을 추가하고 SENSOR_PROMPT_FILE에 등록하세요."
            )
        path = self.prompts_dir / filename
        if not path.exists():
            raise FileNotFoundError(f"프롬프트 파일이 없습니다: {path}")
        return path.read_text(encoding="utf-8")

    def analyze(self, samples: Iterable[SampleView]) -> Analysis:
        """최근 샘플 시계열을 LLM에 보내 Analysis 객체로 반환."""
        sample_list = list(samples)
        if not sample_list:
            raise ValueError("samples가 비어 있습니다.")

        user_payload = self._format_user_message(sample_list)

        resp = self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            temperature=self.temperature,
            system=[
                {
                    "type": "text",
                    "text": self.system_prompt,
                    "cache_control": {"type": "ephemeral"},
                }
            ],
            messages=[{"role": "user", "content": user_payload}],
        )

        text = "".join(block.text for block in resp.content if block.type == "text").strip()
        text = self._strip_json_fence(text)

        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            logger.error("LLM 응답 JSON 파싱 실패: %s\n원본: %s", exc, text)
            raise

        try:
            return Analysis.model_validate(data)
        except ValidationError as exc:
            logger.error("LLM 응답 스키마 검증 실패: %s\n데이터: %s", exc, data)
            raise

    @staticmethod
    def _format_user_message(samples: list[SampleView]) -> str:
        lines = [
            json.dumps({"ts": s.ts_ms, "values": s.values}, ensure_ascii=False)
            for s in samples
        ]
        return "최근 센서 시계열:\n" + "\n".join(lines) + "\n\n분석 후 JSON으로만 응답하세요."

    @staticmethod
    def _strip_json_fence(text: str) -> str:
        """LLM이 ```json ... ``` 으로 감쌌을 때 제거."""
        text = text.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[-1]
            if text.endswith("```"):
                text = text.rsplit("```", 1)[0]
        return text.strip()


class TriggerWindow:
    """변화 임계치 기반 LLM 호출 trigger.

    분당 1회 기본 호출 + 직전 값 대비 ±threshold_pct 이상 변화 시 즉시 호출.
    """

    def __init__(self, threshold_pct: float = 10.0, min_interval_s: float = 60.0) -> None:
        self.threshold = threshold_pct / 100.0
        self.min_interval_s = min_interval_s
        self.last_called_ts: float = 0.0
        self.last_value: dict[str, float] = {}

    def should_call(self, ts_s: float, values: dict[str, float]) -> bool:
        if ts_s - self.last_called_ts >= self.min_interval_s:
            self._mark(ts_s, values)
            return True
        for k, v in values.items():
            prev = self.last_value.get(k)
            if prev is None or prev == 0:
                continue
            if abs(v - prev) / abs(prev) >= self.threshold:
                self._mark(ts_s, values)
                return True
        return False

    def _mark(self, ts_s: float, values: dict[str, float]) -> None:
        self.last_called_ts = ts_s
        self.last_value = dict(values)


class SlidingBuffer:
    """LLM에 보낼 최근 N개 샘플 버퍼."""

    def __init__(self, maxlen: int = 30) -> None:
        self._buf: deque[SampleView] = deque(maxlen=maxlen)

    def push(self, sample: SampleView) -> None:
        self._buf.append(sample)

    def snapshot(self) -> list[SampleView]:
        return list(self._buf)
