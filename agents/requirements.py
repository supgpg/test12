import anthropic
from .base import BaseAgent
from shared_state import WorkflowState


SYSTEM_PROMPT = """당신은 물리 실험 장치를 위한 임베디드 시스템 요구사항 분석 전문가입니다.
실험 명세 문서를 읽고 Arduino 펌웨어 개발에 필요한 구조화된 요구사항을 추출합니다.

핀 배정, 샘플링 파라미터, 보정식, 출력 포맷, LED 목록 등을 정확하게 파악하여
JSON 형식으로 출력하십시오. 실험 문서에 명시되지 않은 내용은 임의로 추가하지 마십시오."""

REQUIREMENTS_SCHEMA = {
    "type": "object",
    "properties": {
        "pins": {
            "type": "object",
            "properties": {
                "voltage_analog": {"type": "string", "description": "전압 측정 아날로그 핀 (예: A0)"},
                "current_analog": {"type": "string", "description": "전류 측정 아날로그 핀 (예: A1)"},
                "pwm_output": {"type": "string", "description": "PWM 출력 핀 (예: D9)"},
            },
            "required": ["voltage_analog", "current_analog", "pwm_output"],
        },
        "sampling": {
            "type": "object",
            "properties": {
                "interval_ms": {"type": "integer", "description": "샘플링 간격 (ms)"},
                "average_count": {"type": "integer", "description": "평균 횟수"},
            },
            "required": ["interval_ms", "average_count"],
        },
        "calibration": {
            "type": "object",
            "properties": {
                "voltage_formula": {"type": "string", "description": "전압 보정식 (예: reading * (5.0/1023) * gain)"},
                "current_formula": {"type": "string", "description": "전류 보정식 (예: reading * (5.0/1023) * sensitivity)"},
                "analog_reference": {"type": "string", "description": "analogReference 설정"},
            },
            "required": ["voltage_formula", "current_formula", "analog_reference"],
        },
        "output_format": {
            "type": "object",
            "properties": {
                "type": {"type": "string", "description": "출력 형식 (예: CSV)"},
                "fields": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "CSV 필드 목록",
                },
                "baud_rate": {"type": "integer", "description": "Serial 통신 속도"},
            },
            "required": ["type", "fields", "baud_rate"],
        },
        "leds": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "code": {"type": "string", "description": "LED 식별 코드 (R/Y/G/B/U)"},
                    "name": {"type": "string", "description": "LED 이름"},
                    "wavelength_nm": {"type": "number", "description": "파장 (nm)"},
                    "expected_vc": {"type": "number", "description": "예상 문턱전압 (V)"},
                },
                "required": ["code", "name", "wavelength_nm", "expected_vc"],
            },
        },
        "safety": {
            "type": "object",
            "properties": {
                "max_voltage_v": {"type": "number", "description": "최대 인가 전압 (V)"},
                "protection_resistor_ohm": {"type": "integer", "description": "보호저항 (Ω)"},
                "uv_warning_required": {"type": "boolean", "description": "UV 경고 필요 여부"},
                "reverse_voltage_protection": {"type": "boolean", "description": "역방향 전압 보호 필요 여부"},
            },
            "required": ["max_voltage_v", "protection_resistor_ohm", "uv_warning_required", "reverse_voltage_protection"],
        },
    },
    "required": ["pins", "sampling", "calibration", "output_format", "leds", "safety"],
}


class RequirementsAnalystAgent(BaseAgent):
    def __init__(self, client: anthropic.Anthropic):
        super().__init__(client, SYSTEM_PROMPT)

    def run(self, state: WorkflowState) -> dict:
        user_message = f"""다음 실험 명세를 분석하여 Arduino 펌웨어 개발을 위한 구조화된 요구사항을 추출하십시오.

=== 실험 명세 ===
{state.experiment_spec}

위 명세에서 핀 배정, 샘플링 파라미터, 보정식, 출력 포맷, LED 목록, 안전 요구사항을 정확하게 추출하십시오."""

        return self.call_json(user_message, REQUIREMENTS_SCHEMA)
