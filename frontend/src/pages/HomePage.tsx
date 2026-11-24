import { ClipboardList, FilePlus2, Gauge, History, ListChecks } from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import Button from '../components/Button'
import EmptyState from '../components/EmptyState'

const STATS = [
  { key: 'total', label: '累计审计', icon: ClipboardList },
  { key: 'score', label: '平均完整度', icon: Gauge },
  { key: 'pending', label: '待补条目', icon: ListChecks },
  { key: 'records', label: '历史记录', icon: History },
] as const

export default function HomePage() {
  const navigate = useNavigate()

  return (
    <div className="mx-auto w-full max-w-page px-4 py-8 sm:px-6 sm:py-10">
      <section className="rounded-card border border-line bg-surface p-6 shadow-soft sm:p-8">
        <h1 className="text-title text-ink">检查论文图表是否写清了复现所需的信息</h1>
        <p className="mt-2 max-w-2xl text-body text-ink-muted">
          粘贴图注与实验方法，逐条核对复现所需信息是否给全。只评估信息完整度，不判断论文对错。
        </p>
        <div className="mt-6">
          <Button onClick={() => navigate('/new')} className="w-full sm:w-auto">
            <FilePlus2 size={18} />
            开始第一次审计
          </Button>
        </div>
      </section>

      <section className="mt-8">
        <div className="flex items-baseline justify-between gap-3">
          <h2 className="text-section text-ink">概览</h2>
          <span className="text-caption text-ink-muted">暂无数据</span>
        </div>
        <div className="mt-3 grid grid-cols-2 gap-3 lg:grid-cols-4">
          {STATS.map(({ key, label, icon: Icon }) => (
            <div key={key} className="rounded-card border border-line bg-surface p-4 shadow-soft">
              <div className="flex items-center gap-2 text-caption text-ink-muted">
                <Icon size={14} />
                <span>{label}</span>
              </div>
              <p className="mt-3 text-title text-ink-muted">—</p>
            </div>
          ))}
        </div>
      </section>

      <section className="mt-8">
        <h2 className="text-section text-ink">最近记录</h2>
        <div className="mt-3">
          <EmptyState
            icon={ClipboardList}
            title="还没有审计记录"
            description="完成第一次审计后，最近记录会显示在这里。"
          />
        </div>
      </section>
    </div>
  )
}
