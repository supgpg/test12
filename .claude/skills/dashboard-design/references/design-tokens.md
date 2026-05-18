# 디자인 토큰

Tailwind config 와 컴포넌트에서 사용할 표준 디자인 토큰. 모든 화면에서 동일하게 사용한다.

## 색상

### Neutral (배경·텍스트·테두리)
| 토큰 | Light | Dark | 용도 |
| --- | --- | --- | --- |
| `bg.base` | `bg-white` | `dark:bg-zinc-950` | 페이지 배경 |
| `bg.card` | `bg-zinc-50` | `dark:bg-zinc-900` | 카드 배경 |
| `bg.elevated` | `bg-white` | `dark:bg-zinc-800` | 모달, 드롭다운 |
| `border.default` | `border-zinc-200` | `dark:border-zinc-800` | 카드/구분선 |
| `text.primary` | `text-zinc-900` | `dark:text-zinc-50` | 주요 텍스트 |
| `text.secondary` | `text-zinc-600` | `dark:text-zinc-400` | 보조 텍스트 |
| `text.muted` | `text-zinc-400` | `dark:text-zinc-500` | 라벨, 캡션 |

### Brand (1색만 사용)
- 메인: `indigo-600` (light) / `indigo-400` (dark)
- 호버: `indigo-700` / `indigo-300`
- 사용처: 주요 액션 버튼, 활성 탭, 링크

### Severity (상태)
| Severity | Light | Dark | 배경 (배지) |
| --- | --- | --- | --- |
| `info` | `text-blue-700` | `dark:text-blue-300` | `bg-blue-50 dark:bg-blue-950` |
| `success` | `text-emerald-700` | `dark:text-emerald-300` | `bg-emerald-50 dark:bg-emerald-950` |
| `warn` | `text-amber-700` | `dark:text-amber-300` | `bg-amber-50 dark:bg-amber-950` |
| `critical` | `text-rose-700` | `dark:text-rose-300` | `bg-rose-50 dark:bg-rose-950` |

### 차트 데이터 색상 (최대 5개 시리즈까지)
정해진 순서대로 사용한다. 무지개 팔레트 금지.
```ts
export const chartColors = [
  '#6366f1', // indigo-500
  '#10b981', // emerald-500
  '#f59e0b', // amber-500
  '#ec4899', // pink-500
  '#06b6d4', // cyan-500
] as const;
```

## 타이포그래피

### 폰트 패밀리
```css
font-family:
  'Pretendard Variable', 'Pretendard',
  'Inter', system-ui, -apple-system,
  'Segoe UI', Roboto, sans-serif;
```

숫자는 등폭 변형 권장:
```css
font-variant-numeric: tabular-nums;
```

### 스케일 (Tailwind 클래스)
| 토큰 | 클래스 | 사이즈 | 줄높이 | 굵기 | 용도 |
| --- | --- | --- | --- | --- | --- |
| `display` | `text-4xl font-semibold tracking-tight` | 36px | 1.1 | 600 | 페이지 헤더 |
| `h1` | `text-2xl font-semibold` | 24px | 1.25 | 600 | 섹션 제목 |
| `h2` | `text-lg font-medium` | 18px | 1.3 | 500 | 카드 제목 |
| `metric` | `text-3xl font-semibold tabular-nums` | 30px | 1.1 | 600 | KPI 수치 |
| `body` | `text-sm` | 14px | 1.5 | 400 | 본문 |
| `caption` | `text-xs uppercase tracking-wide` | 12px | 1.4 | 500 | 라벨 |

## 간격 (Spacing)

8px 그리드를 따른다. 임의 값(`p-[13px]`) 금지.

| 토큰 | Tailwind | 픽셀 | 용도 |
| --- | --- | --- | --- |
| `xs` | `1` | 4px | 아이콘과 텍스트 |
| `sm` | `2` | 8px | 인라인 요소 |
| `md` | `4` | 16px | 카드 간 간격 |
| `lg` | `6` | 24px | 카드 패딩 |
| `xl` | `8` | 32px | 섹션 간 간격 |
| `2xl` | `12` | 48px | 페이지 좌우 여백 |

## 모서리·그림자

- 카드: `rounded-xl` (12px) + `border border-zinc-200 dark:border-zinc-800`
- 그림자는 기본 사용 안 함. 떠 있는 요소(모달, 드롭다운)만 `shadow-lg`
- 버튼: `rounded-lg` (8px)
- 배지: `rounded-full` 또는 `rounded-md`

## 모션

```ts
export const motion = {
  duration: { fast: 150, base: 200, slow: 300 },
  easing: 'cubic-bezier(0.2, 0, 0, 1)',
};
```

`@media (prefers-reduced-motion: reduce)` 에서는 모든 transition 0ms.

## 레이아웃

- 최대 너비: `max-w-7xl` (1280px), 좌우 패딩 `px-4 sm:px-6 lg:px-8`
- 대시보드 그리드: `grid grid-cols-1 lg:grid-cols-3 gap-4`
- 메인 차트 영역: `lg:col-span-2`
- 사이드 카드 스택: `lg:col-span-1 space-y-4`

## Tailwind config 스니펫

```ts
// tailwind.config.ts
import type { Config } from 'tailwindcss';

export default {
  darkMode: 'class',
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      fontFamily: {
        sans: ['Pretendard Variable', 'Pretendard', 'Inter', 'system-ui', 'sans-serif'],
      },
      fontFeatureSettings: {
        nums: '"tnum"',
      },
      borderRadius: {
        xl: '0.75rem',
      },
    },
  },
} satisfies Config;
```
