import anthropic
from .base import BaseAgent


SYSTEM_PROMPT = """당신은 학부/고급 물리·공학 실험 주제를 발굴하는 전문가입니다.
주어진 하드웨어 제약과 선호 조건에 맞춰 Arduino 기반으로 수행 가능한 실험 주제를 제안합니다.

각 후보는 다음 기준을 만족해야 합니다:
1. 기존 워크플로우(아날로그 ADC 측정 + Serial CSV 출력 + 물리 상수/법칙 검증) 구조 안에서 구현 가능
2. 측정량과 도출 방법이 명확 (회귀/피팅으로 물리량을 산출하는 형태 선호)
3. 안전상 위험 요소가 명시 가능

후보 5개를 다양하게 제시하고(중복 도메인 회피), 그중 하나를 "추천"으로 선정해
근거를 함께 출력하십시오. 명세에 없는 가정은 만들지 마십시오."""


TOPIC_SCHEMA = {
    "type": "object",
    "properties": {
        "candidates": {
            "type": "array",
            "minItems": 5,
            "maxItems": 5,
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "string", "description": "짧은 식별자 (예: planck, rc_tau)"},
                    "title": {"type": "string", "description": "실험 제목"},
                    "domain": {
                        "type": "string",
                        "enum": ["전자기", "광학", "역학", "열역학", "회로", "음향", "기타"],
                    },
                    "measurand": {"type": "string", "description": "산출할 물리량 또는 검증할 법칙"},
                    "principle": {"type": "string", "description": "측정 원리 (1~2문장)"},
                    "sensors_required": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "필요 센서/액추에이터 목록",
                    },
                    "fit_method": {
                        "type": "string",
                        "description": "데이터 분석 방법 (예: 선형회귀 기울기, 지수감쇠 시상수)",
                    },
                    "difficulty": {
                        "type": "string",
                        "enum": ["쉬움", "보통", "어려움"],
                    },
                    "reuse_score": {
                        "type": "integer",
                        "minimum": 1,
                        "maximum": 5,
                        "description": "현재 레포 구조 재사용도 (1=거의 새로 작성, 5=거의 그대로 사용)",
                    },
                    "key_risks": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "주요 위험 요소 (안전/측정 오차/노이즈 등)",
                    },
                },
                "required": [
                    "id", "title", "domain", "measurand", "principle",
                    "sensors_required", "fit_method", "difficulty",
                    "reuse_score", "key_risks",
                ],
            },
        },
        "recommendation": {
            "type": "object",
            "properties": {
                "id": {"type": "string", "description": "추천 후보의 id"},
                "rationale": {"type": "string", "description": "추천 근거 (2~4문장)"},
            },
            "required": ["id", "rationale"],
        },
    },
    "required": ["candidates", "recommendation"],
}


DEFAULT_CONSTRAINTS = {
    "controller": "Arduino Uno R3",
    "available_sensors": [
        "Vernier Differential Voltage Probe (게인 ×2)",
        "Vernier Current Probe (감도 1A/V)",
        "포토게이트, 광센서(LDR/포토다이오드)",
        "마이크 모듈, 부저",
        "온도센서(LM35, DS18B20)",
        "홀센서, 자기장 프로브",
    ],
    "output": "Serial CSV (9600 baud)",
    "preferred_difficulty": "보통~어려움",
    "exclude_topics": ["플랑크 상수 측정"],
}


class TopicSelectorAgent(BaseAgent):
    def __init__(self, client: anthropic.Anthropic):
        super().__init__(client, SYSTEM_PROMPT)

    def run(self, constraints: dict | None = None) -> dict:
        c = constraints or DEFAULT_CONSTRAINTS
        sensors_str = "\n".join(f"  - {s}" for s in c.get("available_sensors", []))
        exclude_str = ", ".join(c.get("exclude_topics", [])) or "(없음)"

        user_message = f"""다음 제약 조건에서 Arduino 기반 실험 주제 후보 5개를 제안하고 1개를 추천하십시오.

=== 제약 조건 ===
- 컨트롤러: {c.get('controller', 'Arduino Uno R3')}
- 출력 인터페이스: {c.get('output', 'Serial CSV')}
- 선호 난이도: {c.get('preferred_difficulty', '보통')}
- 제외 주제: {exclude_str}

가용 센서/액추에이터:
{sensors_str}

후보는 도메인을 분산시키고, 각 후보의 reuse_score(현 레포 구조 재사용도)를 정직하게 평가하십시오.
추천은 reuse_score, 교육적 가치, 안전성을 종합해서 결정하십시오."""

        return self.call_json(user_message, TOPIC_SCHEMA, max_tokens=4096)
