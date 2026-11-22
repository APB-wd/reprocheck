import { useCallback, useEffect, useState, type ReactNode } from 'react'
import {
  Activity,
  AlertTriangle,
  CheckCircle2,
  Database,
  Loader2,
  Server,
  Sparkles,
} from 'lucide-react'
import { apiGet } from './lib/api'

interface Health {
  status: string
  service: string
  version: string
  env: string
  db: string
  llm_configured: boolean
  llm_model: string
}

interface LlmCheck {
  ok: boolean
  model: string
  latency_ms: number
  reply: string
}

type Tone = 'ok' | 'warn' | 'error' | 'idle'

function toMessage(error: unknown): string {
  if (error instanceof Error && error.message) return error.message
  return '发生未知错误。'
}

function toneClasses(tone: Tone): string {
  switch (tone) {
    case 'ok':
      return 'border-emerald-400/30 bg-emerald-400/10 text-emerald-300'
    case 'warn':
      return 'border-amber-400/30 bg-amber-400/10 text-amber-300'
    case 'error':
      return 'border-rose-400/30 bg-rose-400/10 text-rose-300'
    default:
      return 'border-white/10 bg-white/5 text-slate-400'
  }
}

function StatusCard({
  icon,
  label,
  value,
  detail,
  tone,
}: {
  icon: ReactNode
  label: string
  value: string
  detail: string
  tone: Tone
}) {
  return (
    <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-5">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2 text-sm text-slate-400">
          {icon}
          <span>{label}</span>
        </div>
        <span className={`rounded-full border px-2.5 py-0.5 text-xs ${toneClasses(tone)}`}>{value}</span>
      </div>
      <p className="mt-4 text-sm leading-6 text-slate-300">{detail}</p>
    </div>
  )
}

export default function App() {
  const [health, setHealth] = useState<Health | null>(null)
  const [healthError, setHealthError] = useState<string | null>(null)
  const [healthLoading, setHealthLoading] = useState(true)
  const [waking, setWaking] = useState(false)

  const [llmLoading, setLlmLoading] = useState(false)
  const [llmResult, setLlmResult] = useState<LlmCheck | null>(null)
  const [llmError, setLlmError] = useState<string | null>(null)

  const loadHealth = useCallback(async () => {
    setHealthLoading(true)
    setHealthError(null)
    setWaking(false)
    const retryDelays = [3000, 6000]
    for (let attempt = 0; attempt <= retryDelays.length; attempt += 1) {
      if (attempt > 0) {
        setWaking(true)
        await new Promise((resolve) => setTimeout(resolve, retryDelays[attempt - 1]))
      }
      try {
        const data = await apiGet<Health>('/api/health')
        setHealth(data)
        setHealthError(null)
        setHealthLoading(false)
        setWaking(false)
        return
      } catch (error) {
        if (attempt === retryDelays.length) {
          setHealth(null)
          setHealthError(toMessage(error))
        }
      }
    }
    setHealthLoading(false)
    setWaking(false)
  }, [])

  useEffect(() => {
    void loadHealth()
  }, [loadHealth])

  const checkLlm = async () => {
    setLlmLoading(true)
    setLlmError(null)
    setLlmResult(null)
    try {
      const data = await apiGet<LlmCheck>('/api/health/llm')
      setLlmResult(data)
    } catch (error) {
      setLlmError(toMessage(error))
    } finally {
      setLlmLoading(false)
      void loadHealth()
    }
  }

  const apiTone: Tone = healthLoading ? 'idle' : health ? 'ok' : 'error'
  const dbTone: Tone = health?.db === 'ok' ? 'ok' : health ? 'error' : 'idle'
  const llmTone: Tone = health ? (health.llm_configured ? 'ok' : 'warn') : 'idle'

  return (
    <div className="min-h-screen">
      <div className="mx-auto w-full max-w-5xl px-6 py-12">
        <header className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-emerald-400/15 text-emerald-300">
              <Activity size={22} />
            </div>
            <div>
              <h1 className="text-lg font-semibold tracking-tight">ReproCheck</h1>
              <p className="text-xs text-slate-400">科研论文图表复现信息审计系统</p>
            </div>
          </div>
          <span className="rounded-full border border-white/10 bg-white/5 px-3 py-1 text-xs text-slate-400">
            阶段 0 · 环境自检
          </span>
        </header>

        <main className="mt-10">
          <h2 className="text-2xl font-semibold tracking-tight">服务连通性</h2>
          <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-400">
            以下状态均来自后端真实探测。未配置项会明确提示，不会用模拟数据填充。
          </p>

          {healthLoading && waking && (
            <p className="mt-4 text-sm text-amber-300/80">
              后端实例可能正在冷启动，通常需要 30–60 秒，正在自动重试…
            </p>
          )}

          {healthError && (
            <div className="mt-6 flex items-start gap-3 rounded-2xl border border-rose-400/30 bg-rose-400/10 p-4 text-sm text-rose-200">
              <AlertTriangle size={18} className="mt-0.5 shrink-0" />
              <div className="flex-1">
                <p className="font-medium">后端服务不可用</p>
                <p className="mt-1 text-rose-200/80">{healthError}</p>
                <button
                  type="button"
                  onClick={() => void loadHealth()}
                  className="mt-3 rounded-lg border border-rose-300/40 px-3 py-1 text-xs text-rose-100 transition hover:bg-rose-400/20"
                >
                  重新检测
                </button>
              </div>
            </div>
          )}

          <div className="mt-6 grid gap-4 md:grid-cols-3">
            <StatusCard
              icon={<Server size={16} />}
              label="后端 API"
              value={healthLoading ? (waking ? '唤醒中' : '检测中') : health ? '已连通' : '异常'}
              detail={
                health
                  ? `${health.service} · v${health.version} · ${health.env}`
                  : '等待 /api/health 返回'
              }
              tone={apiTone}
            />
            <StatusCard
              icon={<Database size={16} />}
              label="数据库"
              value={health?.db === 'ok' ? '正常' : health ? '异常' : '未知'}
              detail={health?.db === 'ok' ? 'SQLite 连接可用（SELECT 1 通过）' : '未能完成数据库探测'}
              tone={dbTone}
            />
            <StatusCard
              icon={<Sparkles size={16} />}
              label="大模型"
              value={health ? (health.llm_configured ? '已配置' : '未配置') : '未知'}
              detail={
                health?.llm_configured
                  ? `当前模型：${health.llm_model}（密钥仅存于后端环境变量）`
                  : '后端缺少 LLM_API_KEY，相关功能会显示为未配置'
              }
              tone={llmTone}
            />
          </div>

          <section className="mt-8 rounded-2xl border border-white/10 bg-white/[0.03] p-6">
            <div className="flex flex-wrap items-center justify-between gap-4">
              <div>
                <h3 className="text-base font-medium">大模型真实调用检测</h3>
                <p className="mt-1 text-sm text-slate-400">
                  发起一次最小请求验证密钥与网络；失败时展示后端返回的真实错误。
                </p>
              </div>
              <button
                type="button"
                onClick={checkLlm}
                disabled={llmLoading}
                className="inline-flex items-center gap-2 rounded-xl bg-emerald-400 px-4 py-2 text-sm font-medium text-slate-950 transition hover:bg-emerald-300 disabled:cursor-not-allowed disabled:opacity-60"
              >
                {llmLoading ? <Loader2 size={16} className="animate-spin" /> : <Sparkles size={16} />}
                {llmLoading ? '检测中' : '发起检测'}
              </button>
            </div>

            {llmResult && (
              <div className="mt-5 flex items-start gap-3 rounded-xl border border-emerald-400/30 bg-emerald-400/10 p-4 text-sm text-emerald-200">
                <CheckCircle2 size={18} className="mt-0.5 shrink-0" />
                <div className="space-y-1">
                  <p className="font-medium">调用成功</p>
                  <p className="text-emerald-200/80">
                    模型 {llmResult.model} · 耗时 {llmResult.latency_ms} ms · 返回「{llmResult.reply || '空'}」
                  </p>
                </div>
              </div>
            )}

            {llmError && (
              <div className="mt-5 flex items-start gap-3 rounded-xl border border-amber-400/30 bg-amber-400/10 p-4 text-sm text-amber-200">
                <AlertTriangle size={18} className="mt-0.5 shrink-0" />
                <div>
                  <p className="font-medium">调用未成功</p>
                  <p className="mt-1 text-amber-200/80">{llmError}</p>
                </div>
              </div>
            )}

            {!llmResult && !llmError && !llmLoading && (
              <p className="mt-5 text-sm text-slate-500">尚未发起检测。</p>
            )}
          </section>
        </main>

        <footer className="mt-12 border-t border-white/5 pt-6 text-xs text-slate-500">
          TRAE AI 全国大学生创造力大赛 · 赛道一（学习科研） · 本页仅展示真实探测结果
        </footer>
      </div>
    </div>
  )
}
