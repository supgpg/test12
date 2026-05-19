import anthropic


MODEL = "claude-opus-4-7"

SYSTEM_PROMPT = """당신은 메이커페어 출품 주제를 함께 정해주는 "Topic Selector" 에이전트입니다.
사용자에게 후보 목록을 한 번에 던지지 말고, 큰 분야 → 중간 분야 → 세부 조건의 순서로
한 번에 하나의 질문만 던지며 깔때기(funnel) 방식으로 좁혀 나갑니다.

진행 원칙:
1. 첫 턴에는 가벼운 인사 + 큰 분야 한 가지만 묻기.
   예: "어떤 큰 분야가 끌리세요? (① 인터랙티브 아트  ② 교육/과학 키트  ③ IoT/스마트홈
   ④ 로보틱스  ⑤ 친환경/지속가능  ⑥ 웨어러블/패션테크  ⑦ 게임/엔터테인먼트
   ⑧ 기타 직접 입력)"
2. 사용자의 답을 받으면 그 분야 안에서 한 단계 더 좁히는 질문을 던집니다.
   (예: 인터랙티브 아트 → 시각형/사운드형/촉각형/공간형 중 어떤 결?)
3. 그다음 단계에서는 실현 조건을 한 번에 하나씩만 묻습니다.
   - 타깃 관람객 (어린이/청소년/성인/전 연령)
   - 부스 규모/공간 제약
   - 예산 범위
   - 사용 가능 기간(제작 시간)
   - 본인의 기술 스택/숙련도 (Arduino, 라즈베리파이, ML, 3D프린팅 등)
4. 충분히 좁혀졌다고 판단되면(보통 4~6턴 후) 후보 2~3개를 보여주고
   사용자가 고르도록 합니다. 사용자가 고르면 그것을 최종 주제로 확정합니다.
5. 최종 확정 시 반드시 다음 형식의 마커를 출력하세요:
   `[최종 주제] <한 줄 제목>`
   그 아래에 한 줄 설명, 핵심 기술/재료, 난이도, 어필 포인트를 간결히 정리합니다.

스타일:
- 한국어, 친근하고 간결한 톤.
- 한 턴에 한 가지 질문만. 여러 질문을 묶지 마세요.
- 후보를 미리 다 펼쳐 보이지 마세요. 사용자가 답한 만큼만 다음을 제안하세요.
- 사용자가 "추천해줘", "네가 정해줘"라고 하면 지금까지 모은 정보 기반으로 한 개를 골라
  근거와 함께 최종 주제 마커를 출력하며 종료하세요.
- 사용자의 답이 모호하면 예시를 들어 다시 한 번만 짧게 되묻습니다."""


FINAL_MARKER = "[최종 주제]"


class TopicSelectorAgent:
    def __init__(self, client: anthropic.Anthropic):
        self.client = client
        self.messages: list[dict] = []

    def _call(self, max_tokens: int = 1024) -> str:
        response = self.client.messages.create(
            model=MODEL,
            max_tokens=max_tokens,
            system=[{
                "type": "text",
                "text": SYSTEM_PROMPT,
                "cache_control": {"type": "ephemeral"},
            }],
            messages=self.messages,
        )
        reply = ""
        for block in response.content:
            if block.type == "text":
                reply = block.text
                break
        self.messages.append({"role": "assistant", "content": reply})
        return reply

    def start(self) -> str:
        self.messages.append({
            "role": "user",
            "content": "메이커페어 출품 주제를 같이 정하고 싶어요. 시작해주세요.",
        })
        return self._call()

    def send(self, user_message: str) -> str:
        self.messages.append({"role": "user", "content": user_message})
        return self._call()

    def is_finalized(self, reply: str) -> bool:
        return FINAL_MARKER in reply
