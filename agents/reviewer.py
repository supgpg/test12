import json
import anthropic
from .base import BaseAgent
from shared_state import WorkflowState


SYSTEM_PROMPT = """당신은 임베디드 시스템 및 물리 실험 장치 코드 리뷰 전문가입니다.
Arduino .ino 코드를 체계적으로 검토하여 안전성, 정확성, 완전성을 평가합니다.

검토 항목 체크리스트:
1. [안전] LED 역방향 전압 보호 로직 존재 여부
2. [안전] 보호저항 100Ω 전제 명시 여부 (주석 또는 상수)
3. [안전] 최대 전압 3.5V 초과 시 경고 및 PWM 정지 로직
4. [안전] UV LED 경고 메시지 출력 로직
5. [정확성] 10비트 ADC 보정 공식: reading × (5.0/1023) 사용 여부
6. [정확성] 전압 게인 계수 적용 여부 (Vernier Differential: ×2)
7. [정확성] 전류 감도 적용 여부 (Current Probe: 1A/V → 1000mA/V)
8. [완전성] CSV 헤더 출력 함수 존재 여부
9. [완전성] CSV 헤더와 데이터 행의 필드 수/순서 일치 여부
10. [완전성] millis() 오버플로우 처리 (unsigned long 타입 사용)
11. [완전성] readAveraged() 함수 구현 여부
12. [완전성] detectThreshold() 함수 구현 여부
13. [완전성] LED 5종 모두 처리 ('R'/'Y'/'G'/'B'/'U')
14. [완전성] setup() 및 loop() 함수 존재 여부

발견된 각 문제에 대해 구체적인 코드 위치와 수정 방법을 명시하십시오."""

REVIEW_SCHEMA = {
    "type": "object",
    "properties": {
        "passed": {
            "type": "boolean",
            "description": "모든 필수 항목 통과 여부",
        },
        "issues": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "category": {
                        "type": "string",
                        "enum": ["안전", "정확성", "완전성"],
                    },
                    "severity": {
                        "type": "string",
                        "enum": ["critical", "major", "minor"],
                    },
                    "description": {
                        "type": "string",
                        "description": "문제 설명",
                    },
                    "fix_suggestion": {
                        "type": "string",
                        "description": "구체적인 수정 방법",
                    },
                },
                "required": ["category", "severity", "description", "fix_suggestion"],
            },
        },
        "checklist": {
            "type": "object",
            "description": "각 검토 항목의 통과 여부",
            "properties": {
                "reverse_voltage_protection": {"type": "boolean"},
                "protection_resistor_noted": {"type": "boolean"},
                "max_voltage_safety": {"type": "boolean"},
                "uv_warning": {"type": "boolean"},
                "adc_correction_formula": {"type": "boolean"},
                "voltage_gain_applied": {"type": "boolean"},
                "current_sensitivity_applied": {"type": "boolean"},
                "csv_header_present": {"type": "boolean"},
                "csv_header_data_match": {"type": "boolean"},
                "millis_overflow_handled": {"type": "boolean"},
                "read_averaged_implemented": {"type": "boolean"},
                "detect_threshold_implemented": {"type": "boolean"},
                "all_leds_handled": {"type": "boolean"},
                "setup_loop_present": {"type": "boolean"},
            },
            "required": [
                "reverse_voltage_protection", "protection_resistor_noted",
                "max_voltage_safety", "uv_warning", "adc_correction_formula",
                "voltage_gain_applied", "current_sensitivity_applied",
                "csv_header_present", "csv_header_data_match",
                "millis_overflow_handled", "read_averaged_implemented",
                "detect_threshold_implemented", "all_leds_handled",
                "setup_loop_present",
            ],
        },
        "summary": {
            "type": "string",
            "description": "전체 리뷰 요약",
        },
    },
    "required": ["passed", "issues", "checklist", "summary"],
}


class CodeReviewerAgent(BaseAgent):
    def __init__(self, client: anthropic.Anthropic):
        super().__init__(client, SYSTEM_PROMPT)

    def run(self, state: WorkflowState) -> dict:
        user_message = f"""다음 Arduino 코드를 체계적으로 검토하십시오.

=== 하드웨어 설정 (검토 기준) ===
{json.dumps(state.hardware_config, ensure_ascii=False, indent=2)}

=== Arduino 코드 ===
{state.arduino_code}

14개 체크리스트 항목을 모두 확인하고, 발견된 문제점을 심각도별로 보고하십시오.
critical 또는 major 문제가 하나라도 있으면 passed=false로 설정하십시오."""

        return self.call_json(user_message, REVIEW_SCHEMA)
