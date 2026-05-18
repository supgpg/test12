"""
Arduino <-> Python 시리얼 브릿지.

표준 프로토콜:
  Arduino -> Python : JSON Lines 형식의 센서 샘플
  Python -> Arduino : JSON Lines 형식의 액추에이터 명령

사용 예::

    bridge = SerialBridge(port="/dev/ttyUSB0", baud=115200)
    for sample in bridge.stream():
        print(sample)
        bridge.send_command(actuator="led", command="on", duration_ms=2000)
"""
from __future__ import annotations

import json
import logging
import threading
import time
from dataclasses import dataclass
from typing import Generator

import serial
import serial.tools.list_ports

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Sample:
    ts_ms: int
    sensor: str
    values: dict[str, float]


class SerialBridge:
    """pyserial 기반 비차단 시리얼 통신 래퍼."""

    def __init__(
        self,
        port: str | None = None,
        baud: int = 115200,
        read_timeout: float = 0.1,
        write_timeout: float = 1.0,
    ) -> None:
        self.port = port or self._autodetect_port()
        self.baud = baud
        self.read_timeout = read_timeout
        self.write_timeout = write_timeout
        self._ser: serial.Serial | None = None
        self._write_lock = threading.Lock()

    @staticmethod
    def _autodetect_port() -> str:
        candidates = list(serial.tools.list_ports.comports())
        for p in candidates:
            desc = (p.description or "").lower()
            if any(kw in desc for kw in ("arduino", "usb-serial", "ch340", "cp210", "ftdi")):
                logger.info("자동 감지된 포트: %s (%s)", p.device, p.description)
                return p.device
        if candidates:
            logger.warning("아두이노 식별 실패, 첫 번째 포트 사용: %s", candidates[0].device)
            return candidates[0].device
        raise RuntimeError("연결된 시리얼 포트를 찾을 수 없습니다. port 인자를 명시하세요.")

    def _open(self) -> serial.Serial:
        ser = serial.Serial(
            self.port,
            baudrate=self.baud,
            timeout=self.read_timeout,
            write_timeout=self.write_timeout,
        )
        time.sleep(2.0)  # Arduino 리셋 대기
        ser.reset_input_buffer()
        return ser

    def _ensure_open(self) -> serial.Serial:
        if self._ser is None or not self._ser.is_open:
            self._ser = self._open()
        return self._ser

    def stream(self) -> Generator[Sample, None, None]:
        """무한 제너레이터. 시리얼에서 JSON Lines 한 줄씩 파싱하여 Sample 반환."""
        backoff = 1.0
        while True:
            try:
                ser = self._ensure_open()
                raw = ser.readline()
                if not raw:
                    continue
                line = raw.decode("utf-8", errors="ignore").strip()
                if not line or not line.startswith("{"):
                    continue
                try:
                    payload = json.loads(line)
                except json.JSONDecodeError:
                    logger.debug("JSON 파싱 실패, 건너뜀: %r", line)
                    continue
                yield Sample(
                    ts_ms=int(payload.get("ts", 0)),
                    sensor=str(payload.get("sensor", "unknown")),
                    values={k: float(v) for k, v in payload.get("values", {}).items()},
                )
                backoff = 1.0
            except (serial.SerialException, OSError) as exc:
                logger.warning("시리얼 오류, %.1f초 후 재연결: %s", backoff, exc)
                self._close()
                time.sleep(backoff)
                backoff = min(backoff * 2, 16.0)

    def send_command(
        self,
        actuator: str,
        command: str | int | float,
        duration_ms: int = 0,
    ) -> None:
        """Python -> Arduino 명령 전송."""
        payload = json.dumps(
            {"actuator": actuator, "command": command, "duration_ms": duration_ms},
            ensure_ascii=True,
        ) + "\n"
        with self._write_lock:
            try:
                ser = self._ensure_open()
                ser.write(payload.encode("utf-8"))
                ser.flush()
            except (serial.SerialException, OSError) as exc:
                logger.error("명령 송신 실패 %s: %s", payload.strip(), exc)
                self._close()

    def _close(self) -> None:
        if self._ser and self._ser.is_open:
            try:
                self._ser.close()
            except Exception:  # noqa: BLE001
                pass
        self._ser = None

    def __enter__(self) -> "SerialBridge":
        self._ensure_open()
        return self

    def __exit__(self, *_exc: object) -> None:
        self._close()
