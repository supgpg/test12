import os
import sys
from dotenv import load_dotenv
import anthropic

from agents import TopicSelectorAgent


def main() -> None:
    load_dotenv()
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("오류: ANTHROPIC_API_KEY 환경변수가 설정되지 않았습니다.")
        sys.exit(1)

    client = anthropic.Anthropic(api_key=api_key)
    agent = TopicSelectorAgent(client)

    audience = "고등학생/대학생"
    duration = "1~2주"
    budget_kr = 100_000
    fields = ["인터랙티브 아트", "로봇/메카트로닉스"]

    print("=" * 60)
    print("메이커페어 주제 선정")
    print("=" * 60)
    print(f"대상: {audience}")
    print(f"기간: {duration}, 예산: {budget_kr:,}원")
    print(f"분야: {', '.join(fields)}")
    print("=" * 60)

    result = agent.run(audience, budget_kr, duration, fields)
    print("\n" + result)


if __name__ == "__main__":
    main()
