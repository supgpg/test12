import os
import sys
import json
from dotenv import load_dotenv
import anthropic

from agents import TopicSelectorAgent

load_dotenv()


def main() -> None:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("오류: ANTHROPIC_API_KEY 환경변수가 설정되지 않았습니다.")
        sys.exit(1)

    client = anthropic.Anthropic(api_key=api_key)
    agent = TopicSelectorAgent(client)

    print("=" * 60)
    print("실험 주제 선정 에이전트")
    print("=" * 60)
    print("\n주제 후보 생성 중...\n")

    result = agent.run()
    candidates = result.get("candidates", [])
    rec = result.get("recommendation", {})

    for i, cand in enumerate(candidates, 1):
        print(f"[{i}] {cand['title']}  (id={cand['id']})")
        print(f"    도메인: {cand['domain']} | 난이도: {cand['difficulty']} | 재사용도: {cand['reuse_score']}/5")
        print(f"    측정량: {cand['measurand']}")
        print(f"    원리:   {cand['principle']}")
        print(f"    분석:   {cand['fit_method']}")
        print(f"    센서:   {', '.join(cand['sensors_required'])}")
        print(f"    위험:   {'; '.join(cand['key_risks'])}")
        print()

    print("-" * 60)
    print(f"추천: {rec.get('id', 'N/A')}")
    print(f"근거: {rec.get('rationale', '')}")
    print("-" * 60)

    out_path = "topic_candidates.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"\n[저장] {out_path}")


if __name__ == "__main__":
    main()
