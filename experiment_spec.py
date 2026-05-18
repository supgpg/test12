LEDS = {
    'R': {'name': '적색(Red)',    'wavelength_nm': 640, 'expected_vc': 1.94},
    'Y': {'name': '황색(Yellow)', 'wavelength_nm': 590, 'expected_vc': 2.10},
    'G': {'name': '녹색(Green)',  'wavelength_nm': 525, 'expected_vc': 2.36},
    'B': {'name': '청색(Blue)',   'wavelength_nm': 465, 'expected_vc': 2.67},
    'U': {'name': '자외선(UV)',   'wavelength_nm': 400, 'expected_vc': 3.10},
}

PLANCK_THEORETICAL = 6.626e-34  # J·s
SPEED_OF_LIGHT = 3e8            # m/s
ELECTRON_CHARGE = 1.602e-19     # C

EXPERIMENT_SPEC = """
# 플랑크 상수 측정 실험 명세

## 실험 목적
LED의 문턱전압(threshold voltage)을 측정하여 플랑크 상수(h)를 실험적으로 결정한다.
각 색상의 LED에 순방향 전압을 인가하면서 전류-전압(I-V) 특성을 측정하고,
문턱전압 Vc와 LED 발광 주파수 ν의 관계식 eVc = hν 를 이용해 h를 산출한다.

## 실험 장치
- Arduino Uno R3
- Vernier MBL 센서:
  - Differential Voltage Probe (전압 측정, 게인 ×2, 아날로그 입력 A0)
  - Current Probe (전류 측정, 감도 1A/V, 아날로그 입력 A1)
- LED 5종: 적색(640nm), 황색(590nm), 녹색(525nm), 청색(465nm), 자외선(400nm)
- 보호저항: 각 LED 직렬 100Ω
- PWM 제어핀: D9 (전압 스윕용)

## 측정 방법
1. Arduino D9 핀에서 PWM 신호를 출력하고 RC 저역통과 필터로 아날로그 전압 생성
2. 전압을 0V에서 3.5V까지 단계적으로 증가시키면서 V, I 동시 측정
3. 각 측정점에서 10회 평균값 사용 (100ms 간격)
4. dI/dV 극대점을 문턱전압으로 결정
5. 5종 LED의 (Vc, ν) 쌍으로 선형 회귀: 기울기 = h/e → h = 기울기 × e

## 데이터 출력 형식
Serial 포트(9600 baud)로 CSV 형식 출력:
  timestamp_ms,led,voltage_V,current_mA

## 안전 요구사항
- 최대 인가 전압: 3.5V (초과 시 경고 출력 및 PWM 정지)
- UV LED 사용 시 직접 시청 금지 경고 출력
- LED 역방향 전압 보호 로직 구현 필수

## 하드웨어 캘리브레이션
- Vernier Differential Voltage Probe: 측정값 × (5.0/1023) × 2.0 = 실제 전압(V)
- Vernier Current Probe: 측정값 × (5.0/1023) × 1000 = 실제 전류(mA)
  (감도: 1A/V → 1000mA/V)
- analogReference: DEFAULT (5V)

## 예상 문턱전압
- 적색(640nm): 약 1.94V
- 황색(590nm): 약 2.10V
- 녹색(525nm): 약 2.36V
- 청색(465nm): 약 2.67V
- 자외선(400nm): 약 3.10V

## 이론값
h = 6.626 × 10⁻³⁴ J·s
e = 1.602 × 10⁻¹⁹ C
c = 3 × 10⁸ m/s
"""
