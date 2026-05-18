---
name: dashboard-design
description: 메이커페어 프로젝트용 센서 데이터 대시보드와 LLM 분석 결과 화면을 모던하고 미려하게 제작하는 디자인 가이드. 실시간 차트·KPI 카드·인사이트 카드·액추에이터 패널 등 컴포넌트 패턴, 색상·타이포·간격 디자인 토큰, 다크 모드/반응형/접근성 가이드를 포함. 대시보드 UI를 만들거나 디자인 결정이 필요할 때 사용.
---

# Dashboard Design Skill

메이커페어 프로젝트의 실시간 센서 모니터링 + LLM 분석 결과 대시보드를 일관되게 미려하게 만들기 위한 디자인 시스템과 컴포넌트 패턴을 제공합니다. Linear / Vercel / Stripe Dashboard / Apple Health 스타일을 참고하여, **데이터를 위한 디자인**(차트 가독성·계층·여백)에 최적화되어 있습니다.

## 이 스킬을 언제 쓰는가
- 센서 데이터 대시보드 페이지를 새로 만들 때
- LLM 분석 결과를 카드/타임라인으로 표현할 때
- 색상·타이포·간격에 대한 결정이 필요할 때
- 다크 모드, 반응형, 접근성을 표준화하고 싶을 때

## 핵심 원칙

### 1. 데이터가 주인공이다
- 장식적 요소(그라데이션 박스, 박스 섀도우 남발) 금지
- 모든 UI 요소는 데이터를 더 잘 읽기 위한 도구
- 차트 > 숫자 > 라벨 > 설명 순서로 시각 계층 확보

### 2. 한 화면에 너무 많은 색을 쓰지 않는다
- 기본은 무채색(slate/zinc). 컬러는 **상태(severity)** 에만 할당
- severity 색: `info=blue-500`, `success=emerald-500`, `warn=amber-500`, `critical=rose-500`
- 강조는 색이 아닌 **굵기·크기·여백** 으로

### 3. 빈 공간을 두려워하지 않는다
- 카드 패딩 최소 24px (`p-6`)
- 카드 간 간격 최소 16px (`gap-4`)
- 수치는 줄 간격 1.2 이하로 타이트하게

### 4. 실시간 데이터의 시각화
- 라인차트는 최근 60초 윈도우 슬라이딩 권장
- 새 데이터 진입 애니메이션은 200ms 이하 (멀미 방지)
- `prefers-reduced-motion: reduce` 존중

### 5. 다크 모드는 옵션이 아니라 기본
- `dark:` Tailwind 변형을 모든 색상 클래스에 짝지어 작성
- 다크 배경은 순수 검정(#000)이 아닌 `zinc-950` 또는 `slate-950`

## 기술 스택 추천

| 분류 | 선택 | 이유 |
| --- | --- | --- |
| 빌드 | Vite + React 18 + TS | 빠른 HMR, 메이커페어 시연 환경에 적합 |
| 스타일 | TailwindCSS v3 | 디자인 토큰 일관성, 학습 곡선 |
| 컴포넌트 | shadcn/ui | 복사형 컴포넌트, 디자인 통제력 |
| 차트 | Recharts | 선언적 React API, 충분한 커스터마이즈 |
| 아이콘 | lucide-react | 일관된 1.5px stroke, 가벼움 |
| 통신 | Server-Sent Events | 단방향 실시간, WebSocket보다 단순 |
| 폰트 | Inter (영문) + Pretendard (한글) | 가독성 + 표 정렬에 강함 |

## 워크플로우

1. `references/design-tokens.md` 를 읽고 Tailwind config에 색상·간격·폰트 토큰을 적용
2. `references/dashboard-template.tsx` 를 `src/dashboard/src/App.tsx` 의 베이스로 복사
3. `references/chart-patterns.md` 에서 사용할 차트 유형(라인/게이지/히트맵) 선택 후 컴포넌트로 추출
4. 필수 컴포넌트 4개를 분리하여 작성:
   - `SensorChart.tsx` (실시간 라인차트)
   - `KpiCard.tsx` (최신값 + 변화율)
   - `InsightCard.tsx` (LLM 분석 결과, severity 배지, 신뢰도 바)
   - `ActuatorPanel.tsx` (액추에이터 상태 + 수동 오버라이드)
5. 다크 모드 토글, 반응형(mobile-first), 접근성 체크리스트 적용
6. 가능하면 `npm run dev` 로 브라우저에서 시각 확인. 시각 확인이 어려운 환경이면 사용자에게 직접 확인을 요청

## 접근성 체크리스트

- 모든 색상 대비 4.5:1 이상 (WCAG AA)
- 차트는 색상 외에 **모양/라벨** 도 함께 사용
- 인터랙티브 요소 포커스 링 (`focus-visible:ring-2`)
- `aria-live="polite"` 영역으로 LLM 인사이트 알림
- 키보드만으로 모든 액추에이터 오버라이드 가능

## 참고 파일

- `references/design-tokens.md` — 색상·타이포·간격 토큰 정의
- `references/chart-patterns.md` — 차트 유형별 Recharts 코드 스니펫
- `references/dashboard-template.tsx` — 전체 페이지 골격 (그대로 복사해서 시작)

## 안티 패턴 (피해야 할 것)

- ❌ Bootstrap 기본 테마 그대로 사용 (메이커페어에서 너무 흔함)
- ❌ 모든 카드에 화려한 그라데이션 배경
- ❌ 한 화면에 5개 이상의 컬러
- ❌ 폰트 종류 3개 이상
- ❌ 차트에 무지개 팔레트 (`#ff0000, #00ff00, ...`)
- ❌ 마진/패딩 임의값 (`pt-[13px]` 같은 비표준 값)
- ❌ 다크 모드 미고려
