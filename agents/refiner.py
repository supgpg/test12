import json
import anthropic
from .base import BaseAgent
from shared_state import WorkflowState


SYSTEM_PROMPT = """당신은 Arduino 펌웨어 코드 수정 전문가입니다.
코드 리뷰 결과를 바탕으로 Arduino .ino 코드의 모든 문제점을 수정합니다.

수정 원칙:
1. 리뷰에서 지적된 모든 critical, major 문제를 반드시 해결
2. 기존 코드 구조와 스타일을 최대한 유지
3. 수정 시 새로운 버그가 생기지 않도록 주의
4. 수정 후 완전한 .ino 코드 전체를 출력

코드 블록 마커 없이 순수 Arduino 코드만 출력하십시오."""

REFINER_SCHEMA = {
    "type": "object",
    "properties": {
        "code": {
            "type": "string",
            "description": "수정된 완전한 Arduino .ino 소스 코드",
        },
        "changes_made": {
            "type": "array",
            "items": {"type": "string"},
            "description": "수행된 수정 사항 목록",
        },
    },
    "required": ["code", "changes_made"],
}


class RefinerAgent(BaseAgent):
    def __init__(self, client: anthropic.Anthropic):
        super().__init__(client, SYSTEM_PROMPT)

    def run(self, state: WorkflowState) -> str:
        issues = state.review_result.get("issues", [])
        issues_text = "\n".join(
            f"[{i['severity'].upper()}] [{i['category']}] {i['description']}\n  수정 방법: {i['fix_suggestion']}"
            for i in issues
        )

        user_message = f"""다음 Arduino 코드의 리뷰 결과를 바탕으로 모든 문제점을 수정하십시오.

=== 리뷰 결과 요약 ===
{state.review_result.get('summary', '')}

=== 수정이 필요한 문제점 ===
{issues_text if issues_text else "없음"}

=== 체크리스트 결과 ===
{json.dumps(state.review_result.get('checklist', {}), ensure_ascii=False, indent=2)}

=== 현재 Arduino 코드 ===
{state.arduino_code}

=== 하드웨어 설정 ===
{json.dumps(state.hardware_config, ensure_ascii=False, indent=2)}

모든 critical과 major 문제를 수정한 완전한 .ino 코드를 출력하십시오.
(이번이 {state.revision_count + 1}번째 수정입니다.)"""

        result = self.call_json(user_message, REFINER_SCHEMA, max_tokens=8192)

        if result.get("changes_made"):
            print(f"  수정 사항:")
            for change in result["changes_made"]:
                print(f"    - {change}")

        return result.get("code", state.arduino_code)
