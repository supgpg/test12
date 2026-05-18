"""
LLM 분석 결과를 액추에이터 명령으로 변환하여 SerialBridge로 전달.

안전 가드:
  - confidence < min_confidence 이면 명령 무시
  - 동일 (actuator, command) 1초 이내 재실행 차단
  - severity == "critical" 이면 부저를 무조건 활성화
"""
from __future__ import annotations

import logging
import time
from dataclasses import dataclass

from llm_dispatcher import Analysis
from serial_bridge import SerialBridge

logger = logging.getLogger(__name__)


@dataclass
class GuardConfig:
    min_confidence: float = 0.6
    debounce_s: float = 1.0
    critical_buzzer_ms: int = 3000


class ActuatorRouter:
    def __init__(self, bridge: SerialBridge, config: GuardConfig | None = None) -> None:
        self.bridge = bridge
        self.config = config or GuardConfig()
        self._last_dispatch: dict[str, tuple[float, str | int | float]] = {}

    def dispatch(self, analysis: Analysis) -> bool:
        """LLM 분석 결과를 받아 액추에이터로 명령 전송. 실제 송신 여부 반환."""
        if analysis.severity == "critical":
            self._send("buzzer", "on", self.config.critical_buzzer_ms, reason="critical")

        if analysis.confidence < self.config.min_confidence:
            logger.info(
                "신뢰도 부족(%.2f<%.2f), 명령 무시: %s",
                analysis.confidence, self.config.min_confidence, analysis.action,
            )
            return False

        action = analysis.action
        if action.actuator == "none":
            return False

        if self._is_debounced(action.actuator, action.command):
            logger.debug("디바운스, 동일 명령 무시: %s=%s", action.actuator, action.command)
            return False

        self._send(action.actuator, action.command, action.duration_ms, reason="llm")
        return True

    def manual_override(
        self,
        actuator: str,
        command: str | int | float,
        duration_ms: int = 0,
    ) -> None:
        """사용자 수동 오버라이드. 가드 무시."""
        self._send(actuator, command, duration_ms, reason="manual")

    def _is_debounced(self, actuator: str, command: str | int | float) -> bool:
        prev = self._last_dispatch.get(actuator)
        if prev is None:
            return False
        prev_ts, prev_cmd = prev
        return (time.monotonic() - prev_ts) < self.config.debounce_s and prev_cmd == command

    def _send(
        self,
        actuator: str,
        command: str | int | float,
        duration_ms: int,
        reason: str,
    ) -> None:
        logger.info("[%s] %s <- %s (%dms)", reason, actuator, command, duration_ms)
        self.bridge.send_command(actuator, command, duration_ms)
        self._last_dispatch[actuator] = (time.monotonic(), command)
