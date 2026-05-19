import anthropic
from .base import BaseAgent


SYSTEM_PROMPT = """당신은 메이커페어 출품작 기획 전문가입니다.
제작자의 대상 관객, 예산, 기간, 관심 분야를 바탕으로 임팩트 있고 실현 가능한
Arduino 기반 프로젝트 주제를 추천합니다.

좋은 메이커페어 주제의 조건:
- 시각/청각/촉각적으로 즉시 눈에 띄는 데모성
- 관람객이 직접 상호작용할 수 있는 인터랙티브 요소
- 주어진 기간/예산 내에서 실제로 완성 가능한 범위
- 단순 키트 조립이 아닌 창의적 결합 또는 새로운 해석

각 주제는 다음을 포함하여 구체적으로 제안하십시오:
1. 프로젝트 제목 (한 줄, 호기심을 자극)
2. 핵심 컨셉 (2~3문장)
3. 동작 방식 (관람객 입장에서 무엇을 보고 경험하는지)
4. 필요 부품 및 예상 단가
5. 사용 기술/원리 (어떤 센서·액추에이터·알고리즘)
6. 제작 일정 (주차별 마일스톤)
7. 메이커페어 어필 포인트 (왜 이 작품이 눈에 띄는가)

후보 3개를 제시한 뒤, 마지막에 가장 추천하는 1개를 이유와 함께 선정하십시오."""


class TopicSelectorAgent(BaseAgent):
    def __init__(self, client: anthropic.Anthropic):
        super().__init__(client, SYSTEM_PROMPT)

    def run(self, audience: str, budget_kr: int, duration: str, fields: list[str]) -> str:
        fields_str = ", ".join(fields)
        user_message = f"""다음 조건에 맞는 메이커페어 출품작 주제를 정해주십시오.

=== 출품 조건 ===
- 대상 관객: {audience}
- 제작 기간: {duration}
- 예산: {budget_kr:,}원 이내
- 선호 분야: {fields_str}
- 플랫폼: Arduino (Uno/Nano/ESP32 등 자유 선택)

조건을 모두 만족하는 후보 3개를 제시하고, 최종 1개를 선정해 주십시오.
선정된 주제는 관람객이 30초 안에 "와!" 할 수 있는 임팩트가 있어야 합니다."""

        return self.call_text(user_message, max_tokens=4096, use_thinking=True)
