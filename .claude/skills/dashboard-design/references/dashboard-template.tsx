/**
 * 메이커페어 대시보드 페이지 골격.
 * `src/dashboard/src/App.tsx` 에 복사한 후 프로젝트에 맞게 조정.
 *
 * 전제:
 *   - Vite + React 18 + TS + Tailwind + Recharts
 *   - 백엔드가 /events 경로로 SSE 송신 (data: {"sample": {...}, "analysis": {...}})
 */
import { useEffect, useMemo, useState } from 'react';
import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from 'recharts';
import { AlertTriangle, Cpu, Power, Sun, Moon } from 'lucide-react';

interface Sample {
  ts: number;
  sensor: string;
  values: Record<string, number>;
}

interface Analysis {
  diagnosis: string;
  severity: 'info' | 'success' | 'warn' | 'critical';
  action: { actuator: string; command: string | number; duration_ms: number };
  explanation_ko: string;
  confidence: number;
}

const severityStyles: Record<Analysis['severity'], string> = {
  info: 'bg-blue-50 text-blue-700 dark:bg-blue-950 dark:text-blue-300',
  success: 'bg-emerald-50 text-emerald-700 dark:bg-emerald-950 dark:text-emerald-300',
  warn: 'bg-amber-50 text-amber-700 dark:bg-amber-950 dark:text-amber-300',
  critical: 'bg-rose-50 text-rose-700 dark:bg-rose-950 dark:text-rose-300',
};

export default function App() {
  const [samples, setSamples] = useState<Sample[]>([]);
  const [analysis, setAnalysis] = useState<Analysis | null>(null);
  const [connected, setConnected] = useState(false);
  const [dark, setDark] = useState(true);

  useEffect(() => {
    document.documentElement.classList.toggle('dark', dark);
  }, [dark]);

  useEffect(() => {
    const es = new EventSource('/events');
    es.onopen = () => setConnected(true);
    es.onerror = () => setConnected(false);
    es.onmessage = (e) => {
      const msg = JSON.parse(e.data) as { sample?: Sample; analysis?: Analysis };
      if (msg.sample) {
        const cutoff = Date.now() - 60_000;
        setSamples((prev) => [...prev.filter((s) => s.ts >= cutoff), msg.sample!]);
      }
      if (msg.analysis) setAnalysis(msg.analysis);
    };
    return () => es.close();
  }, []);

  const chartData = useMemo(
    () =>
      samples.map((s) => {
        const firstKey = Object.keys(s.values)[0];
        return { ts: s.ts, value: s.values[firstKey] };
      }),
    [samples],
  );

  const latestKpi = samples.at(-1);

  return (
    <div className="min-h-screen bg-white text-zinc-900 dark:bg-zinc-950 dark:text-zinc-50">
      <header className="border-b border-zinc-200 dark:border-zinc-800">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-4 sm:px-6 lg:px-8">
          <div className="flex items-center gap-3">
            <Cpu className="h-6 w-6 text-indigo-600 dark:text-indigo-400" />
            <h1 className="text-lg font-semibold tracking-tight">메이커페어 2026 대시보드</h1>
          </div>
          <div className="flex items-center gap-3 text-xs text-zinc-500">
            <span
              className={`inline-flex h-2 w-2 rounded-full ${
                connected ? 'bg-emerald-500' : 'bg-rose-500'
              }`}
              aria-label={connected ? '연결됨' : '연결 끊김'}
            />
            <span>{connected ? '연결됨' : '연결 끊김'}</span>
            <button
              onClick={() => setDark((d) => !d)}
              className="rounded-md p-1.5 hover:bg-zinc-100 dark:hover:bg-zinc-900 focus-visible:ring-2 focus-visible:ring-indigo-500"
              aria-label="테마 전환"
            >
              {dark ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
            </button>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-7xl px-4 py-6 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 gap-4 lg:grid-cols-3">
          <Card className="lg:col-span-2">
            <CardHeader title="실시간 센서 데이터" caption="최근 60초" />
            <div className="px-2">
              <ResponsiveContainer width="100%" height={280}>
                <LineChart data={chartData} margin={{ top: 8, right: 16, bottom: 8, left: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="rgb(228 228 231 / 0.4)" />
                  <XAxis
                    dataKey="ts"
                    tickFormatter={(t) => new Date(t).toLocaleTimeString().slice(3, 8)}
                    stroke="rgb(113 113 122)"
                    fontSize={12}
                  />
                  <YAxis stroke="rgb(113 113 122)" fontSize={12} width={40} />
                  <Tooltip
                    contentStyle={{
                      background: 'rgb(24 24 27)',
                      border: 'none',
                      borderRadius: 8,
                      color: 'white',
                      fontSize: 12,
                    }}
                    labelFormatter={(t) => new Date(t as number).toLocaleTimeString()}
                  />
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
            </div>
          </Card>

          <div className="space-y-4">
            <KpiCard latest={latestKpi} />
            <InsightCard analysis={analysis} />
            <ActuatorCard analysis={analysis} />
          </div>
        </div>
      </main>
    </div>
  );
}

function Card({ children, className = '' }: { children: React.ReactNode; className?: string }) {
  return (
    <section
      className={`rounded-xl border border-zinc-200 bg-zinc-50 p-6 dark:border-zinc-800 dark:bg-zinc-900 ${className}`}
    >
      {children}
    </section>
  );
}

function CardHeader({ title, caption }: { title: string; caption?: string }) {
  return (
    <div className="mb-4 flex items-baseline justify-between">
      <h2 className="text-base font-medium">{title}</h2>
      {caption && (
        <span className="text-xs uppercase tracking-wide text-zinc-500">{caption}</span>
      )}
    </div>
  );
}

function KpiCard({ latest }: { latest?: Sample }) {
  if (!latest) {
    return (
      <Card>
        <CardHeader title="최신 측정값" />
        <p className="text-sm text-zinc-500">데이터 수신 대기 중...</p>
      </Card>
    );
  }
  return (
    <Card>
      <CardHeader title="최신 측정값" caption={latest.sensor} />
      <div className="space-y-1">
        {Object.entries(latest.values).map(([k, v]) => (
          <div key={k} className="flex items-baseline justify-between">
            <span className="text-xs uppercase tracking-wide text-zinc-500">{k}</span>
            <span className="text-2xl font-semibold tabular-nums">{v.toFixed(1)}</span>
          </div>
        ))}
      </div>
    </Card>
  );
}

function InsightCard({ analysis }: { analysis: Analysis | null }) {
  if (!analysis) {
    return (
      <Card>
        <CardHeader title="LLM 인사이트" />
        <p className="text-sm text-zinc-500">분석 결과 대기 중...</p>
      </Card>
    );
  }
  return (
    <Card>
      <CardHeader title="LLM 인사이트" />
      <div aria-live="polite" className="space-y-3">
        <span
          className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-xs font-medium ${severityStyles[analysis.severity]}`}
        >
          <AlertTriangle className="h-3 w-3" />
          {analysis.severity.toUpperCase()}
        </span>
        <p className="text-sm leading-relaxed">{analysis.explanation_ko}</p>
        <div>
          <div className="mb-1 flex items-center justify-between text-xs text-zinc-500">
            <span>신뢰도</span>
            <span className="tabular-nums">{(analysis.confidence * 100).toFixed(0)}%</span>
          </div>
          <div className="h-1.5 w-full overflow-hidden rounded-full bg-zinc-200 dark:bg-zinc-800">
            <div
              className="h-full rounded-full bg-indigo-600 dark:bg-indigo-400"
              style={{ width: `${analysis.confidence * 100}%` }}
            />
          </div>
        </div>
      </div>
    </Card>
  );
}

function ActuatorCard({ analysis }: { analysis: Analysis | null }) {
  const action = analysis?.action;
  return (
    <Card>
      <CardHeader title="액추에이터" />
      <div className="flex items-center justify-between">
        <div>
          <div className="text-xs uppercase tracking-wide text-zinc-500">
            {action?.actuator ?? '대기'}
          </div>
          <div className="text-lg font-medium">{String(action?.command ?? '—')}</div>
        </div>
        <button
          className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-3 py-2 text-sm font-medium text-white hover:bg-indigo-700 focus-visible:ring-2 focus-visible:ring-indigo-500 dark:bg-indigo-500 dark:hover:bg-indigo-400"
          onClick={() => fetch('/override', { method: 'POST' })}
        >
          <Power className="h-4 w-4" />
          오버라이드
        </button>
      </div>
    </Card>
  );
}
