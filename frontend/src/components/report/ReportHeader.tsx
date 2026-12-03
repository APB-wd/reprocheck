function formatTime(value?: string): string {
  if (!value) return '审计时间 —'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return '审计时间 —'
  return `审计时间 ${date.toLocaleString('zh-CN', { hour12: false })}`
}

interface ReportHeaderProps {
  title?: string
  domain?: string
  createdAt?: string
  itemCount?: number
}

export default function ReportHeader({ title, domain, createdAt, itemCount }: ReportHeaderProps) {
  return (
    <section className="rounded-card border border-line bg-surface p-4 shadow-soft sm:p-6">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div className="min-w-0">
          <h1 className="text-title text-ink break-words">{title ?? '未命名审计'}</h1>
          <div className="mt-2 flex flex-wrap items-center gap-x-3 gap-y-1.5 text-caption text-ink-muted">
            <span className="rounded-control border border-line px-2 py-0.5">{domain ?? '未选择领域'}</span>
            <span>{formatTime(createdAt)}</span>
          </div>
        </div>
        <span className="rounded-full border border-line bg-canvas px-2.5 py-1 text-caption text-ink-muted">
          {itemCount === undefined ? '暂无数据' : `${itemCount} 条`}
        </span>
      </div>
    </section>
  )
}
