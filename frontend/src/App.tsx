import { Activity } from 'lucide-react'

export default function App() {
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
            阶段 0 · 结构占位
          </span>
        </header>

        <main className="mt-10">
          <section className="rounded-2xl border border-white/10 bg-white/[0.03] p-8">
            <h2 className="text-xl font-semibold tracking-tight">页面占位</h2>
            <p className="mt-3 max-w-2xl text-sm leading-6 text-slate-400">
              本轮只搭建目录结构与接口骨架，完整页面在下一轮实现。所有网络请求统一由
              <code className="mx-1 rounded bg-white/10 px-1.5 py-0.5 text-xs text-slate-200">
                src/api/client.ts
              </code>
              发起。
            </p>
          </section>
        </main>

        <footer className="mt-12 border-t border-white/5 pt-6 text-xs text-slate-500">
          TRAE AI 全国大学生创造力大赛 · 赛道一（学习科研）
        </footer>
      </div>
    </div>
  )
}
