import json
import anthropic
from .base import BaseAgent
from shared_state import WorkflowState


SYSTEM_PROMPT = """당신은 Arduino Uno R3 펌웨어 개발 전문가입니다.
물리 실험 장치를 위한 완전하고 즉시 컴파일 가능한 Arduino .ino 코드를 작성합니다.

코드 작성 원칙:
1. 모든 상수는 파일 상단의 설정 블록에 집중
2. 함수는 단일 책임 원칙 준수
3. Serial 출력은 CSV 형식 엄수
4. 안전 제한 로직 반드시 포함
5. millis() 오버플로우 대응 코드 포함
6. UV LED 선택 시 경고 메시지 출력
7. LED 역방향 전압 보호 로직 구현
8. dI/dV 극대점으로 문턱전압 실시간 탐지

필수 함수:
- setup(): Serial 초기화, 핀 모드 설정
- loop(): LED 선택 수신 및 측정 루프 제어
- runMeasurement(char led): 지정 LED의 전압 스윕 측정
- readAveraged(int pin, int n): n회 평균값 반환
- applyVoltageCalibration(int raw): 전압 보정 적용
- applyCurrentCalibration(int raw): 전류 보정 적용
- detectThreshold(float* voltages, float* currents, int count): dI/dV 극대점 탐지
- printCSVHeader(): CSV 헤더 출력
- printCSVRow(unsigned long ts, char led, float v, float i): CSV 행 출력

코드 블록만 출력하고, 설명 텍스트는 포함하지 마십시오.
```cpp 마커 없이 순수 Arduino 코드만 출력하십시오."""

ARDUINO_CODE_SCHEMA = {
    "type": "object",
    "properties": {
        "code": {
            "type": "string",
            "description": "완전한 Arduino .ino 소스 코드",
        },
    },
    "required": ["code"],
}


class CodeGeneratorAgent(BaseAgent):
    def __init__(self, client: anthropic.Anthropic):
        super().__init__(client, SYSTEM_PROMPT)

    def run(self, state: WorkflowState) -> str:
        user_message = f"""다음 요구사항과 하드웨어 설정을 기반으로 완전한 Arduino .ino 코드를 작성하십시오.

=== 구조화된 요구사항 ===
{json.dumps(state.requirements, ensure_ascii=False, indent=2)}

=== 하드웨어 설정 ===
{json.dumps(state.hardware_config, ensure_ascii=False, indent=2)}

=== 실험 명세 ===
{state.experiment_spec}

요구사항:
1. 상단 설정 상수 블록: 핀 번호, 게인, 감도, 최대 전압, 샘플링 파라미터
2. setup(): Serial 9600 초기화, 핀 모드 설정, 시작 메시지 출력
3. loop(): Serial 입력('R'/'Y'/'G'/'B'/'U') 수신 후 해당 LED 측정 실행
4. runMeasurement(): PWM 0→MAX_SAFE 스윕, 각 단계에서 readAveraged() 호출, CSV 출력
5. readAveraged(): 지정 핀에서 n회 측정 후 평균 반환
6. applyVoltageCalibration(): ADC raw → 전압(V) 변환
7. applyCurrentCalibration(): ADC raw → 전류(mA) 변환
8. detectThreshold(): 수집된 V-I 데이터에서 dI/dV 극대점 찾기
9. 안전 로직: 전압 3.5V 초과 시 경고 출력 + PWM 즉시 0으로 리셋
10. UV 경고: 'U' 선택 시 직접 시청 금지 경고 출력
11. 역방향 전압 보호: PWM 값이 음수가 되지 않도록 처리
12. millis() 오버플로우: unsigned long 타입 사용 및 차이값 계산으로 처리
13. CSV 헤더: timestamp_ms,led,voltage_V,current_mA"""

        result = self.call_json(user_message, ARDUINO_CODE_SCHEMA, max_tokens=8192)
        return result.get("code", "")
