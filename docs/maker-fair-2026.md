# 메이커페어 2026 팀 에이전트 사용 가이드

대성고 2/3학년 2026 메이커페어 프로젝트를 위한 Claude Code 기반 자동화 워크플로우.

## 시스템 구성

### 3개의 Sub-Agent (`.claude/agents/`)
| 에이전트 | 역할 | 모델 | 주요 산출물 |
| --- | --- | --- | --- |
| `topic-selector` | 웹 검색·5가지 필터링·유저 합의로 주제 확정 | opus | `docs/topic.md` |
| `program-planner` | BOM·회로·데이터 흐름·LLM·UI 상세 설계 | opus | `docs/plan.md` |
| `code-implementer` | Arduino·Python·React 코드 작성 + 테스트 | sonnet | `src/...` |

### 2개의 Skill (`.claude/skills/`)
| 스킬 | 역할 |
| --- | --- |
| `dashboard-design` | 모던한 실시간 센서 대시보드 UI 디자인 시스템 |
| `arduino-llm-pipeline` | 시리얼↔Python↔LLM↔액추에이터 표준 파이프라인 |

## 사용 방법

### Step 1. 주제 선정
Claude Code 세션에서:
```
topic-selector 에이전트를 사용해서 메이커페어 주제를 정해줘.
```
→ 에이전트가 웹 검색·필터링·유저 피드백을 반복하며 `docs/topic.md` 를 생성합니다.

### Step 2. 상세 설계
```
program-planner 에이전트로 주제를 바탕으로 계획을 세워줘.
```
→ `docs/plan.md` 가 생성되며, BOM·회로·LLM 호출·UI 까지 모두 포함됩니다.

### Step 3. 코드 구현
```
code-implementer 에이전트로 계획대로 코드를 작성해줘.
```
→ `src/arduino/`, `src/pipeline/`, `src/dashboard/`, `tests/` 가 생성됩니다.

### Step 4. 실행 (학생 PC에서)

#### Arduino
1. Arduino IDE 또는 `arduino-cli` 로 `src/arduino/sensor_node.ino` 업로드
2. 라이브러리 매니저에서 코드 상단 주석에 명시된 의존 라이브러리 설치

#### Python 파이프라인
```bash
cd src/pipeline
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # ANTHROPIC_API_KEY, SERIAL_PORT 입력
python main.py
```

#### 대시보드
```bash
cd src/dashboard
npm install
npm run dev   # http://localhost:5173
```

## 평가 기준 대응

PDF에 명시된 6개 평가 기준에 대해 본 시스템이 어떻게 기여하는지:

| 평가 항목 | 비중 | 본 시스템의 기여 |
| --- | --- | --- |
| 아이디어 창의성 | 20% | `topic-selector` 가 LLM 차별성 기준을 통과한 주제만 선정 |
| 문제해결 창의성 | 20% | LLM이 실시간 시계열을 맥락화하여 단순 임계치 이상의 판단 |
| 작품 완성도 | 20% | 표준 프로토콜 + 자동 테스트로 통합성 확보 |
| 보고서 완성도 | 20% | `docs/topic.md`, `docs/plan.md` 가 그대로 보고서 초안 |
| 제품화 가능성 | 10% | 비용 최적화(캐싱·trigger) + 안전 가드 내장 |
| 발표 | 10% | 미려한 대시보드(`dashboard-design`)로 시연 임팩트 |

## 일정 (PDF 기준)

- **신청**: 2026.05.15 ~ 05.22 → 본 가이드 즉시 활용 가능
- **제출**: 2026.06.15 ~ 06.17 → 약 4주 작업 기간
  - 1주차: 주제 선정 + 부품 주문
  - 2주차: Arduino + Python 파이프라인 통합
  - 3주차: 대시보드 + 통합 테스트
  - 4주차: 영상 촬영 + 보고서 마무리

## 파일 트리

```
/home/user/test12/
├── .claude/
│   ├── agents/
│   │   ├── topic-selector.md
│   │   ├── program-planner.md
│   │   └── code-implementer.md
│   └── skills/
│       ├── dashboard-design/
│       │   ├── SKILL.md
│       │   └── references/
│       │       ├── design-tokens.md
│       │       ├── chart-patterns.md
│       │       └── dashboard-template.tsx
│       └── arduino-llm-pipeline/
│           ├── SKILL.md
│           ├── scripts/
│           │   ├── serial_bridge.py
│           │   ├── llm_dispatcher.py
│           │   └── actuator_controller.py
│           └── prompts/
│               ├── dht_temperature.md
│               ├── ultrasonic.md
│               ├── photoresistor.md
│               ├── gas.md
│               └── pir_motion.md
└── docs/
    └── maker-fair-2026.md   (이 문서)
```

## 자주 묻는 질문

**Q. 학생이 처음 클로드 코드 세션을 열었을 때 어떻게 시작해야 하나요?**
A. `topic-selector 에이전트로 시작` 한 문장이면 됩니다. 나머지는 에이전트가 안내합니다.

**Q. 센서를 추가하고 싶어요.**
A. `.claude/skills/arduino-llm-pipeline/prompts/<센서이름>.md` 를 새로 만들고, 같은 폴더의 `scripts/llm_dispatcher.py` 의 `SENSOR_PROMPT_FILE` 매핑에 등록하세요.

**Q. 비용이 얼마나 나오나요?**
A. 분당 1회 호출 + 프롬프트 캐싱 적용 시, claude-sonnet-4-6 기준 시간당 수십 원 수준입니다. 정확한 수치는 `docs/plan.md` 의 5번 섹션에서 계산됩니다.

**Q. LLM 응답이 JSON이 아니라 자유 텍스트로 와요.**
A. `LLMDispatcher` 가 자동으로 ```json 코드펜스를 벗겨내지만, 그래도 실패하면 system prompt 끝에 "반드시 JSON으로만 응답" 강조 문구를 추가하세요.
