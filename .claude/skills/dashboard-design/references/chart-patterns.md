# 차트 패턴 (Recharts)

메이커페어 대시보드에서 자주 쓰이는 차트 5종 + 코드 스니펫. 모두 다크 모드 호환.

## 공통 설정

```tsx
import {
  ResponsiveContainer,
  LineChart, Line, AreaChart, Area,
  BarChart, Bar, RadialBarChart, RadialBar,
  XAxis, YAxis, Tooltip, CartesianGrid, ReferenceLine,
} from 'recharts';

const chartTheme = {
  grid: 'rgb(228 228 231 / 0.5)',      // zinc-200/50
  gridDark: 'rgb(39 39 42 / 0.5)',     // zinc-800/50
  axis: 'rgb(113 113 122)',            // zinc-500
  tooltipBg: 'rgb(24 24 27)',          // zinc-900
};
```

## 1. 실시간 라인차트 (센서 시계열)

가장 기본. 60초 슬라이딩 윈도우.

```tsx
interface Sample { ts: number; value: number }

export function SensorLineChart({
  data,
  unit,
  threshold,
}: {
  data: Sample[];
  unit: string;
  threshold?: number;
}) {
  return (
    <ResponsiveContainer width="100%" height={240}>
      <LineChart data={data} margin={{ top: 8, right: 16, bottom: 0, left: 0 }}>
        <CartesianGrid stroke={chartTheme.grid} strokeDasharray="3 3" vertical={false} />
        <XAxis
          dataKey="ts"
          tickFormatter={(t) => new Date(t).toLocaleTimeString().slice(3, 8)}
          stroke={chartTheme.axis}
          fontSize={12}
        />
        <YAxis
          stroke={chartTheme.axis}
          fontSize={12}
          tickFormatter={(v) => `${v}${unit}`}
          width={48}
        />
        <Tooltip
          contentStyle={{
            background: chartTheme.tooltipBg,
            border: 'none',
            borderRadius: 8,
            color: 'white',
            fontSize: 12,
          }}
          labelFormatter={(t) => new Date(t).toLocaleTimeString()}
        />
        {threshold != null && (
          <ReferenceLine y={threshold} stroke="#f43f5e" strokeDasharray="4 4" />
        )}
        <Line
          type="monotone"
          dataKey="value"
          stroke="#6366f1"
          strokeWidth={2}
          dot={false}
          isAnimationActive={false}
        />
      </LineChart>
    </ResponsiveContainer>
  );
}
```

**주의**: 실시간 갱신 시 `isAnimationActive={false}` 필수. 안 그러면 매 렌더마다 처음부터 다시 그려서 깜빡임 발생.

## 2. 영역차트 (누적 측정값)

총량, 적산값 강조에 적합.

```tsx
<AreaChart data={data}>
  <defs>
    <linearGradient id="fillIndigo" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stopColor="#6366f1" stopOpacity={0.3} />
      <stop offset="100%" stopColor="#6366f1" stopOpacity={0} />
    </linearGradient>
  </defs>
  <Area type="monotone" dataKey="value" stroke="#6366f1" fill="url(#fillIndigo)" />
</AreaChart>
```

## 3. 멀티시리즈 라인차트 (온도 + 습도 등)

```tsx
const series = [
  { key: 'temp_c', name: '온도', unit: '°C', color: '#6366f1' },
  { key: 'hum_pct', name: '습도', unit: '%', color: '#10b981' },
];

<LineChart data={data}>
  {series.map((s) => (
    <Line
      key={s.key}
      dataKey={s.key}
      name={s.name}
      stroke={s.color}
      strokeWidth={2}
      dot={false}
    />
  ))}
  <Legend />
</LineChart>
```

**팁**: 단위가 다른 두 시리즈는 `<YAxis yAxisId="left" />` `<YAxis yAxisId="right" orientation="right" />` 로 분리.

## 4. 반원 게이지 (단일 측정값 강조)

거리·조도·가스 농도 등 "한 가지 값" 을 직관적으로.

```tsx
export function Gauge({ value, max, unit, label }: {
  value: number; max: number; unit: string; label: string;
}) {
  const pct = Math.min(100, (value / max) * 100);
  const data = [{ name: label, value: pct, fill: '#6366f1' }];

  return (
    <div className="relative">
      <ResponsiveContainer width="100%" height={180}>
        <RadialBarChart
          innerRadius="70%"
          outerRadius="100%"
          data={data}
          startAngle={180}
          endAngle={0}
        >
          <RadialBar dataKey="value" cornerRadius={8} background={{ fill: 'rgb(228 228 231 / 0.5)' }} />
        </RadialBarChart>
      </ResponsiveContainer>
      <div className="absolute inset-x-0 bottom-4 text-center">
        <div className="text-3xl font-semibold tabular-nums">
          {value.toFixed(1)}<span className="text-base text-zinc-500 ml-1">{unit}</span>
        </div>
        <div className="text-xs uppercase tracking-wide text-zinc-500">{label}</div>
      </div>
    </div>
  );
}
```

## 5. 빈도 막대차트 (이벤트 카운트)

PIR 모션 감지, 버튼 입력 등 이산 이벤트.

```tsx
<BarChart data={data}>
  <CartesianGrid strokeDasharray="3 3" vertical={false} stroke={chartTheme.grid} />
  <XAxis dataKey="bucket" />
  <YAxis allowDecimals={false} />
  <Bar dataKey="count" fill="#6366f1" radius={[4, 4, 0, 0]} />
</BarChart>
```

## 데이터 갱신 패턴 (slidingWindow)

```ts
function useSlidingWindow<T extends { ts: number }>(maxAgeMs: number) {
  const [data, setData] = useState<T[]>([]);
  const append = useCallback((sample: T) => {
    const cutoff = Date.now() - maxAgeMs;
    setData((prev) => [...prev.filter((d) => d.ts >= cutoff), sample]);
  }, [maxAgeMs]);
  return { data, append };
}
```

SSE 메시지에서 `append(sample)` 호출만 하면 자동으로 오래된 데이터 제거.
