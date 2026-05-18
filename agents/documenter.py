import json
import anthropic
from .base import BaseAgent
from shared_state import WorkflowState


SYSTEM_PROMPT = """당신은 물리 실험 장치 소프트웨어 문서화 전문가입니다.
Arduino 코드에 명확한 인라인 주석을 추가하고, 실험자를 위한 README를 작성합니다.

주석 원칙:
- 각 함수의 역할과 파라미터 설명
- 핵심 알고리즘(dI/dV, 보정식) 설명
- 상수값의 물리적 의미 명시
- 안전 관련 코드에 경고 주석 추가

README 구성:
1. 실험 개요 및 원리
2. 회로 연결 방법 (ASCII 다이어그램 포함)
3. Arduino IDE 업로드 방법
4. 측정 절차
5. Serial 출력 데이터 형식 설명
6. 데이터 분석 방법 (h 계산법)
7. 주의사항 및 안전 지침"""

DOCUMENTER_SCHEMA = {
    "type": "object",
    "properties": {
        "commented_code": {
            "type": "string",
            "description": "인라인 주석이 추가된 완전한 Arduino .ino 코드",
        },
        "readme": {
            "type": "string",
            "description": "마크다운 형식의 README.md 내용",
        },
    },
    "required": ["commented_code", "readme"],
}


class DocumentationAgent(BaseAgent):
    def __init__(self, client: anthropic.Anthropic):
        super().__init__(client, SYSTEM_PROMPT)

    def run(self, state: WorkflowState) -> tuple[str, str]:
        user_message = f"""다음 Arduino 코드에 인라인 주석을 추가하고 README.md를 작성하십시오.

=== 최종 Arduino 코드 ===
{state.arduino_code}

=== 실험 요구사항 ===
{json.dumps(state.requirements, ensure_ascii=False, indent=2)}

=== 하드웨어 설정 ===
{json.dumps(state.hardware_config, ensure_ascii=False, indent=2)}

=== 원본 실험 명세 ===
{state.experiment_spec}

요구사항:
1. commented_code: 모든 함수, 주요 상수, 알고리즘에 한국어 주석 추가
2. readme: 다음을 포함하는 완전한 README.md
   - 실험 원리 설명 (eVc = hν 관계식)
   - ASCII 회로도 (Arduino + LED + 저항 + Vernier 센서)
   - 업로드 및 실행 방법
   - Serial Monitor 출력 예시
   - 데이터 분석 방법 (Python/Excel에서 h 계산하는 방법)
   - 안전 지침 (UV LED 주의사항 포함)"""

        result = self.call_json(user_message, DOCUMENTER_SCHEMA, max_tokens=8192)
        return result.get("commented_code", state.arduino_code), result.get("readme", "")
