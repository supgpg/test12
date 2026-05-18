---
name: arduino-llm-pipeline
description: 아두이노 시리얼 통신 → Python 데이터 수신 → LLM API(Anthropic) 호출 → 결과 파싱 → 제어 명령 반환까지의 전체 파이프라인을 구현하는 스킬. 센서 종류(DHT 온습도/HC-SR04 초음파/CDS 조도/MQ 가스/PIR 모션)에 따라 프롬프트 템플릿을 자동 선택. 메이커페어 프로젝트의 핵심 데이터 흐름을 만들 때 사용.
---

# Arduino ↔ LLM Pipeline Skill

아두이노에서 수집한 센서 데이터를 LLM(Anthropic Claude)으로 보내 분석하고, 결과를 다시 아두이노로 보내 액추에이터를 자동 제어하는 **end-to-end 파이프라인** 을 표준화된 방식으로 구축합니다.

## 이 스킬을 언제 쓰는가
- 메이커페어 프로젝트의 핵심 로직(수집 → 분석 → 제어)을 구현할 때
- 새로운 센서를 추가하면서 LLM 프롬프트 템플릿을 골라야 할 때
- Anthropic SDK 호출에 프롬프트 캐싱을 적용해 비용을 줄이고 싶을 때
- 시리얼 통신의 표준 JSON 프로토콜을 따르고 싶을 때

## 시스템 아키텍처

```
┌──────────┐  JSON Lines   ┌──────────────┐   Anthropic API   ┌─────────┐
│ Arduino  │ ────115200──► │ SerialBridge │ ──────────────►   │ Claude  │
│  Sensor  │ ◄────────cmd  │   (Python)   │ ◄── JSON resp ──  │ Sonnet  │
└──────────┘               │      ↓        │                   └─────────┘
                           │ LLMDispatcher │
                           │      ↓        │
                           │ Actuator Ctrl │ ──cmd──► Arduino Actuator
                           └──────────────┘
                                   ↓
                                  SSE
                                   ↓
                              Dashboard
```

## 표준 시리얼 프로토콜

### Arduino → Python (센서 데이터, JSON Lines)
```json
{"ts": 12345, "sensor": "dht22", "values": {"temp_c": 24.3, "hum_pct": 58.1}}
{"ts": 12346, "sensor": "hcsr04", "values": {"dist_cm": 87.4}}
```
- 줄당 하나의 JSON
- `ts` 는 Arduino `millis()` (Python 측에서 wall clock으로 변환)
- `sensor` 는 프롬프트 라우팅 키
- `values` 는 센서별 자유 형식 (스칼라만, 객체 중첩 금지)

### Python → Arduino (제어 명령)
```json
{"actuator": "fan", "command": "on", "duration_ms": 5000}
{"actuator": "servo", "command": 90, "duration_ms": 0}
```
- 한 줄에 하나
- `command` 는 string("on"/"off") 또는 number(0~255 PWM, 0~180 각도)
- `duration_ms` 0이면 무한 유지

## 핵심 컴포넌트

### `scripts/serial_bridge.py`
- 시리얼 포트 자동 검색 + 재연결 + JSON Lines 스트리밍
- `SerialBridge(port, baud).stream()` → 제너레이터로 Sample 객체 반환
- `send_command(actuator, command, duration_ms)` 로 역방향 송신

### `scripts/llm_dispatcher.py`
- Anthropic SDK 래퍼
- **프롬프트 캐싱 필수** (`cache_control={"type": "ephemeral"}`)
- 센서 타입 → `prompts/<sensor>.md` 자동 로드
- 응답 JSON 파싱 + Pydantic 검증
- 모델 기본값: `claude-sonnet-4-6`

### `scripts/actuator_controller.py`
- LLM 응답의 action 필드를 검증 후 SerialBridge로 전달
- 안전 가드: `confidence < 0.6` 시 무시, 중복 명령 1초 디바운스, critical 시 즉시 부저
- 수동 오버라이드 큐 우선순위

## 센서 → 프롬프트 매핑 테이블

| `sensor` 값 | 프롬프트 파일 | 추천 액추에이터 |
| --- | --- | --- |
| `dht22` / `dht11` | `prompts/dht_temperature.md` | 팬, 히터, LCD 알림 |
| `hcsr04` | `prompts/ultrasonic.md` | 부저, LED, 자동 도어 |
| `cds` / `bh1750` | `prompts/photoresistor.md` | LED 조명 PWM |
| `mq2` / `mq7` / `mq135` | `prompts/gas.md` | 환기 팬, 알람 |
| `pir` | `prompts/pir_motion.md` | 조명, 카메라 트리거 |

새 센서를 추가하면 `prompts/` 폴더에 새 파일을 만들고 위 표에 한 줄 추가.

## 워크플로우

1. **계획 확인**: `docs/plan.md` 에서 사용 센서·액추에이터 목록 파악
2. **스크립트 복사**: `cp -r .claude/skills/arduino-llm-pipeline/scripts src/pipeline/` (또는 import만)
3. **프롬프트 선택**: 사용 센서에 맞는 `prompts/<sensor>.md` 만 복사
4. **config 작성**: `src/pipeline/config.py` 에 포트·센서 타입·임계치 정의
5. **Arduino 스케치**: 표준 프로토콜에 맞춰 `Serial.println(...)` 작성
6. **테스트**:
   - 시리얼 없이 mock 입력으로 `LLMDispatcher.analyze()` 호출 검증
   - 실제 보드 연결 시 `python -m src.pipeline.main`
7. **비용 확인**: 첫 1시간 호출 후 Anthropic 콘솔에서 토큰 사용량 확인

## Anthropic SDK 사용 모범 사례

```python
import anthropic

client = anthropic.Anthropic()

resp = client.messages.create(
    model="claude-sonnet-4-6",
    max_tokens=512,
    system=[
        {
            "type": "text",
            "text": SYSTEM_PROMPT,           # 센서 도메인 + JSON 스키마
            "cache_control": {"type": "ephemeral"},   # 캐싱
        }
    ],
    messages=[
        {"role": "user", "content": user_payload}
    ],
)
```

- **시스템 프롬프트는 반드시 캐싱**. 5분 TTL, 동일 prefix 반복 호출 시 큰 비용 절감.
- `max_tokens` 는 응답 JSON 크기에 맞춰 작게 (대부분 512면 충분).
- `temperature=0.2` 권장 (시계열 분석은 deterministic).

## 비용 관리 팁

- 분당 1회 호출이 기본 (필요 시 더 자주). 분당 5회 초과 시 비용 급증.
- 변화 임계치 기반 trigger: 직전 샘플 대비 ±10% 이상 변화 시에만 호출
- 윈도우 다운샘플링: 30초 윈도우를 5개 포인트로 압축해서 전송
- 캐싱 hit ratio 80% 이상을 목표로 시스템 프롬프트 변경 최소화

## 안티 패턴

- ❌ 매 센서 샘플마다 LLM 호출 (10배 이상 과금)
- ❌ 시스템 프롬프트에 매번 다른 timestamp 삽입 → 캐시 무효화
- ❌ 응답을 free-form text로 받기 (파싱 실패율 ↑) → JSON 스키마 강제
- ❌ confidence 무시하고 모든 명령 실행 → 오작동 가능
- ❌ Serial.flush() 누락으로 명령 손실
- ❌ API 키를 코드에 하드코딩

## 참고 파일

- `scripts/serial_bridge.py` — pyserial 래퍼
- `scripts/llm_dispatcher.py` — Anthropic SDK + 프롬프트 캐싱 + 라우팅
- `scripts/actuator_controller.py` — 액추에이터 명령 디스패치
- `prompts/dht_temperature.md` — 온습도 분석 프롬프트
- `prompts/ultrasonic.md` — 거리/접근 감지 프롬프트
- `prompts/photoresistor.md` — 조도 기반 조명 제어 프롬프트
- `prompts/gas.md` — 가스 농도 모니터링 프롬프트
- `prompts/pir_motion.md` — 모션 감지 프롬프트
