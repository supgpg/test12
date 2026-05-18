# 메이커페어 2026 주제 후보군 (Step 1: 폭넓은 수집)

## 검색 기반 후보 (15개)

| # | 주제 | 핵심 센서 | LLM 역할 | 출력 방식 | 출처 |
| --- | --- | --- | --- | --- | --- |
| 1 | 교실 공기질·집중도 코치 | MQ-135, CO2(MH-Z19), DHT22 | 실시간 공기질 → 학습 집중도 추세 분석, 환기 시점 추천, 학생 컨디션 코칭 | OLED + 환기팬 자동제어 + 대시보드 그래프 | [CO2와 학습](https://pmc.ncbi.nlm.nih.gov/articles/PMC12206041/), [Arduino 공기질](https://projecthub.arduino.cc/Arduino_Genuino/air-quality-monitoring-9cda72) |
| 2 | 노인 낙상 감지·응급 안내 시스템 | MPU6050(가속도/자이로), 심박센서 | 낙상 패턴 분류 + 의식 회복 여부 추정 + 보호자 안내 메시지 자동 생성 | LED·부저 + LCD에 응급 대응 안내 + 보호자 알림 | [Fall Detection](https://www.ijraset.com/research-paper/fall-detection-system-for-elderly-care) |
| 3 | AI 스마트팜(식물 진단 챗봇) | 토양수분, DHT22, CDS(조도), 수위센서 | 잎/줄기 상태 + 환경 데이터 → 병해/영양 결핍 진단, 사용자 한글 자연어 조언 | 자동 급수 펌프 + LED 보조광 + 대시보드 진단 카드 | [스마트팜 AI](https://journal.kci.go.kr/jksci/archive/articlePdf?artiId=ART002880896) |
| 4 | 교실 소음 신호등 + AI 분석 | 사운드센서(MAX9814) | 소음 패턴 분류(잡담/이동/이상소음), 수업 분위기 리포트 자동 작성 | 신호등 LED + OLED + 일일 리포트 PDF | [Classroom Noise](https://www.annexpublishers.com/articles/JEPC/5201-Arduino-Use-in-Education-Systems.pdf) |
| 5 | 청소년 스트레스 모니터링 워치 | 심박(MAX30102), GSR, 온도 | HRV 패턴 → 스트레스 단계 분류 + 호흡/휴식 가이드 자연어 코칭 | LED 색상 변화 + 부저 알림 + 대시보드 | [Stress Wearable](https://pmc.ncbi.nlm.nih.gov/articles/PMC9919280/) |
| 6 | 미세먼지·환경 알림 챗봇 | PMS5003, MQ-135, BMP280 | 외부/실내 미세먼지 + 날씨 → 외출/창문 개폐/마스크 착용 자연어 권고 | LED 신호등 + 서보(창문 자동 닫힘) + 대시보드 | [MQ-135 모니터링](https://www.makerguides.com/air-pollution-monitoring-and-alert-system-using-arduino-and-mq135/) |
| 7 | 스마트 가스 누출 감시 + 119 안내 | MQ-2, MQ-7, 온도센서 | 누출 패턴/유형 식별 + 대응 매뉴얼 자연어 안내 + 부모님 자동 메시지 | 부저 + 릴레이(밸브 차단) + LCD 응급 가이드 | [Gas Leak Detection](https://www.knowledgehut.com/blog/cloud-computing/iot-projects) |
| 8 | 도서관/공부방 자세 코치 | 초음파(HC-SR04), MPU6050, CDS | 책상 거리/자세/조도 → 자세 점수 + 학습 환경 자연어 피드백 | LED 경고 + 진동모터 + 대시보드 자세 추적 | [Real-time Plot](https://create.arduino.cc/projecthub/highvoltages/arduino-real-time-plotting-with-python-5a6a5a) |
| 9 | 우산/외출 AI 비서 | BMP280, DHT22, CDS | 기온/습도/기압 + 외부 날씨 API → 외출 추천 자연어 메시지 | LED + 음성(부저 멜로디) + 대시보드 | [Weather Station](https://www.knowledgehut.com/blog/cloud-computing/iot-projects) |
| 10 | 반려식물 감정 챗봇 | 토양수분, DHT22, CDS, 마이크 | 식물 상태 → "식물이 말하는" 1인칭 메시지 생성(감성적) | OLED 얼굴 표정 + 자동 급수 | [Plant Sound](https://smartfactoria.com/content/) |
| 10A | 폐기물 자동 분류 챗봇 | 컬러센서(TCS3200), 초음파, 무게(로드셀) | 쓰레기 종류 분류 + 분리수거 가이드 + 통계 분석 | 서보(분류 박스) + OLED 안내 + 대시보드 | [트래시 IoT](https://www.knowledgehut.com/blog/cloud-computing/iot-projects) |
| 11 | 침수·홍수 조기 경보 시스템 | 수위센서, 빗물센서, BMP280 | 강수 패턴 + 수위 변화 → 침수 위험도 자연어 경보 | 부저 + 펌프 자동 작동 + 카카오톡 알림 | [기후환경 이슈](https://www.newspenguin.com/news/articleView.html?idxno=20976) |
| 12 | 직매립 폐기물 추적 분리 챗봇 | 무게(로드셀), 컬러센서, RFID | 폐기물 분류 정확도 점수 + 한 달 분리수거 리포트 | LCD + LED 신호등 | [환경 이슈 2026](https://www.newspenguin.com/news/articleView.html?idxno=20976) |
| 13 | 에너지 사용량 코치 | 전류센서(ACS712), 조도, PIR | 가전 사용 패턴 분석 + 절약 제안 자연어 + 탄소 발자국 계산 | 릴레이(자동 차단) + LCD + 대시보드 | [재생에너지](https://www.newspenguin.com/news/articleView.html?idxno=20976) |
| 14 | 야간 안전 귀가 동반자 | PIR, 마이크, CDS, GPS | 위험 상황(어둠+이상소음) 감지 + 안내 멘트 + 가족 알림 | LED + 부저 + 대시보드 | [Smart Home AI](https://www.knowledgehut.com/blog/cloud-computing/iot-projects) |
| 15 | 동물 침입 감지 + AI 식별 | PIR, 초음파, 카메라(선택) | 침입 패턴 분류(고양이/너구리/사람) + 대응 추천 | LED 발광 + 부저 + 대시보드 알림 | [Maker Faire Italy](https://makerfairerome.eu/en/blog/maker-faire-room-2025-sustainability-5-projects-not-to-be-missed-theres-even-a-lid-that-listens-pasta/) |

## 추가 도메인 관찰

- 2026년 핵심 환경 이슈: **직매립 금지, 미세먼지/대기질, 도시 침수, 가습기살균제(실내공기)**
- Maker Faire Rome 2025 트렌드: **지속가능성, AI 감지, IoT 자동화** (예: Volterra Blue Sentinel, 스마트 파스타 뚜껑, Medu-camera)
- 학생 친화 트렌드: **AI 코칭(교육/건강), 환경 데이터 시각화, 자동 진단 챗봇**

## 다음 단계

Step 2에서 5가지 조건으로 필터링하여 shortlist 작성.
