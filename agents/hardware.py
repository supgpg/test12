import json
import anthropic
from .base import BaseAgent
from shared_state import WorkflowState


SYSTEM_PROMPT = """당신은 Vernier MBL 센서와 Arduino를 이용한 물리 실험 장치 설계 전문가입니다.
요구사항 명세를 바탕으로 하드웨어 설정 파라미터(센서 게인, 감도, PWM 해상도, 전압 분배 계수 등)를
정밀하게 계산하고 JSON 형식으로 출력합니다.

Vernier 센서 사양:
- Differential Voltage Probe: 게인 ×2 (측정 범위 ±6V → Arduino 0-5V로 변환)
- Current Probe: 감도 1A/V (1V 출력 = 1A 전류)

Arduino Uno R3 사양:
- ADC: 10비트 (0-1023)
- analogReference DEFAULT: 5V
- PWM: D9 핀, 8비트 (0-255), 기본 주파수 490Hz"""

HARDWARE_SCHEMA = {
    "type": "object",
    "properties": {
        "voltage_sensor": {
            "type": "object",
            "properties": {
                "model": {"type": "string"},
                "gain": {"type": "number", "description": "전압 게인 계수"},
                "adc_to_voltage_factor": {"type": "number", "description": "ADC 값을 전압으로 변환하는 계수"},
                "formula": {"type": "string", "description": "전압 계산 공식"},
            },
            "required": ["model", "gain", "adc_to_voltage_factor", "formula"],
        },
        "current_sensor": {
            "type": "object",
            "properties": {
                "model": {"type": "string"},
                "sensitivity_a_per_v": {"type": "number", "description": "전류 감도 (A/V)"},
                "adc_to_current_ma_factor": {"type": "number", "description": "ADC 값을 mA로 변환하는 계수"},
                "formula": {"type": "string", "description": "전류 계산 공식"},
            },
            "required": ["model", "sensitivity_a_per_v", "adc_to_current_ma_factor", "formula"],
        },
        "pwm": {
            "type": "object",
            "properties": {
                "pin": {"type": "string"},
                "resolution_bits": {"type": "integer"},
                "max_value": {"type": "integer"},
                "frequency_hz": {"type": "integer"},
                "voltage_per_step": {"type": "number", "description": "PWM 1스텝당 전압 변화량 (V)"},
                "max_safe_pwm_value": {"type": "integer", "description": "안전 전압(3.5V) 대응 PWM 값"},
            },
            "required": ["pin", "resolution_bits", "max_value", "frequency_hz", "voltage_per_step", "max_safe_pwm_value"],
        },
        "adc": {
            "type": "object",
            "properties": {
                "resolution_bits": {"type": "integer"},
                "max_value": {"type": "integer"},
                "reference_voltage_v": {"type": "number"},
                "reference_type": {"type": "string"},
            },
            "required": ["resolution_bits", "max_value", "reference_voltage_v", "reference_type"],
        },
        "protection": {
            "type": "object",
            "properties": {
                "series_resistor_ohm": {"type": "integer"},
                "max_led_voltage_v": {"type": "number"},
                "max_led_current_ma": {"type": "number", "description": "보호저항 기준 최대 전류"},
            },
            "required": ["series_resistor_ohm", "max_led_voltage_v", "max_led_current_ma"],
        },
    },
    "required": ["voltage_sensor", "current_sensor", "pwm", "adc", "protection"],
}


class HardwareConfigAgent(BaseAgent):
    def __init__(self, client: anthropic.Anthropic):
        super().__init__(client, SYSTEM_PROMPT)

    def run(self, state: WorkflowState) -> dict:
        user_message = f"""다음 요구사항을 바탕으로 하드웨어 설정 파라미터를 계산하십시오.

=== 구조화된 요구사항 ===
{json.dumps(state.requirements, ensure_ascii=False, indent=2)}

=== 원본 실험 명세 ===
{state.experiment_spec}

각 센서의 변환 계수, PWM 제어 파라미터, ADC 설정, 보호 회로 파라미터를 정밀하게 계산하여 출력하십시오.
특히 ADC 10비트(0-1023) 기준 각 센서의 변환 공식을 명확히 제시하십시오."""

        return self.call_json(user_message, HARDWARE_SCHEMA)
