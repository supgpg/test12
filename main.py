import os
import sys
from pathlib import Path
from dotenv import load_dotenv
import anthropic

from shared_state import WorkflowState
from experiment_spec import EXPERIMENT_SPEC
from agents import (
    RequirementsAnalystAgent,
    HardwareConfigAgent,
    CodeGeneratorAgent,
    CodeReviewerAgent,
    RefinerAgent,
    DocumentationAgent,
)

load_dotenv()

OUTPUT_DIR = Path(__file__).parent / "output"
MAX_REVIEW_ITERATIONS = 3


def save_outputs(state: WorkflowState) -> None:
    OUTPUT_DIR.mkdir(exist_ok=True)

    ino_path = OUTPUT_DIR / "planck_measurement.ino"
    ino_path.write_text(state.final_code, encoding="utf-8")
    print(f"\n[저장] {ino_path}")

    readme_path = OUTPUT_DIR / "README.md"
    readme_path.write_text(state.readme, encoding="utf-8")
    print(f"[저장] {readme_path}")


def run_workflow(experiment_spec: str) -> WorkflowState:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("오류: ANTHROPIC_API_KEY 환경변수가 설정되지 않았습니다.")
        print("  .env 파일에 ANTHROPIC_API_KEY=<your-key> 를 추가하거나")
        print("  환경변수로 직접 설정하십시오.")
        sys.exit(1)

    client = anthropic.Anthropic(api_key=api_key)
    state = WorkflowState(experiment_spec=experiment_spec)

    print("=" * 60)
    print("플랑크 상수 측정 Arduino 코드 생성 워크플로우")
    print("=" * 60)

    print("\n[1/6] 요구사항 분석 중...")
    state.requirements = RequirementsAnalystAgent(client).run(state)
    print(f"  핀 배정: {state.requirements.get('pins', {})}")
    print(f"  LED 수: {len(state.requirements.get('leds', []))}종")
    print(f"  샘플링: {state.requirements.get('sampling', {})}")

    print("\n[2/6] 하드웨어 설정 계산 중...")
    state.hardware_config = HardwareConfigAgent(client).run(state)
    vs = state.hardware_config.get("voltage_sensor", {})
    cs = state.hardware_config.get("current_sensor", {})
    print(f"  전압 센서: {vs.get('model', 'N/A')} (게인 ×{vs.get('gain', 'N/A')})")
    print(f"  전류 센서: {cs.get('model', 'N/A')} (감도 {cs.get('sensitivity_a_per_v', 'N/A')}A/V)")

    print("\n[3/6] Arduino 코드 생성 중...")
    state.arduino_code = CodeGeneratorAgent(client).run(state)
    line_count = len(state.arduino_code.splitlines()) if state.arduino_code else 0
    print(f"  생성된 코드: {line_count}줄")

    print("\n[4/6] 코드 리뷰 및 개선 루프 시작...")
    for iteration in range(MAX_REVIEW_ITERATIONS):
        print(f"\n  리뷰 {iteration + 1}/{MAX_REVIEW_ITERATIONS}회차...")
        state.review_result = CodeReviewerAgent(client).run(state)

        passed = state.review_result.get("passed", False)
        issues = state.review_result.get("issues", [])
        critical_count = sum(1 for i in issues if i.get("severity") == "critical")
        major_count = sum(1 for i in issues if i.get("severity") == "major")
        minor_count = sum(1 for i in issues if i.get("severity") == "minor")

        print(f"  결과: {'통과' if passed else '실패'}")
        print(f"  문제: critical={critical_count}, major={major_count}, minor={minor_count}")

        if passed:
            print("  리뷰 통과!")
            break

        if iteration < MAX_REVIEW_ITERATIONS - 1:
            print(f"\n  코드 개선 중... ({iteration + 1}번째 수정)")
            state.arduino_code = RefinerAgent(client).run(state)
            state.revision_count += 1
        else:
            print(f"\n경고: {MAX_REVIEW_ITERATIONS}회 리뷰 후에도 모든 문제가 해결되지 않았습니다.")
            print("남은 문제점:")
            for issue in issues:
                if issue.get("severity") in ("critical", "major"):
                    print(f"  [{issue['severity'].upper()}] {issue['description']}")

    print("\n[5/6] 문서화 중...")
    state.final_code, state.readme = DocumentationAgent(client).run(state)
    final_line_count = len(state.final_code.splitlines()) if state.final_code else 0
    print(f"  최종 코드: {final_line_count}줄 (주석 포함)")
    print(f"  README: {len(state.readme)}자")

    print("\n[6/6] 파일 저장 중...")
    save_outputs(state)

    print("\n" + "=" * 60)
    print("워크플로우 완료!")
    print(f"총 수정 횟수: {state.revision_count}회")
    print(f"출력 디렉토리: {OUTPUT_DIR.resolve()}")
    print("=" * 60)

    return state


if __name__ == "__main__":
    run_workflow(EXPERIMENT_SPEC)
