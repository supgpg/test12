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

    print("=" * 60)
    print("메이커페어 주제 선정 — Topic Selector")
    print("종료하려면 빈 줄 입력 또는 Ctrl+C")
    print("=" * 60)

    reply = agent.start()
    print(f"\n에이전트: {reply}\n")
    if agent.is_finalized(reply):
        return

    while True:
        try:
            user_input = input("나: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not user_input:
            break

        reply = agent.send(user_input)
        print(f"\n에이전트: {reply}\n")
        if agent.is_finalized(reply):
            print("=" * 60)
            print("주제 확정 완료.")
            print("=" * 60)
            break


if __name__ == "__main__":
    main()
