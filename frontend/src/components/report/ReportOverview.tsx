import type { AuditScore, AuditStatus } from '../../api/client'
import { STATUS_META, STATUS_ORDER } from '../../constants/status'
import ScoreCharts from './ScoreCharts'

interface ReportOverviewProps {
  counts?: Record<AuditStatus, number>
  score: AuditScore | null
  scoreLoading: boolean
  scoreError: string
}

export default function ReportOverview({ counts, score, scoreLoading, scoreError }: ReportOverviewProps) {
  const total = counts ? STATUS_ORDER.reduce((sum, status) => sum + counts[status], 0) : 0
  const hasData = counts !== undefined && total > 0

  return (
    <div className="mt-4 space-y-4">
      <ScoreCharts score={score} loading={scoreLoading} error={scoreError} />

      <section className="rounded-card border border-line bg-surface p-4 shadow-soft sm:p-5">
        <div className="flex flex-wrap items-baseline justify-between gap-2">
          <h2 className="text-section text-ink">状态分布</h2>
          <p className="text-caption text-ink-muted">
            {hasData ? `共 ${total} 条检查要素` : '暂无条目数据'}
          </p>
        </div>
        <dl className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-4">
          {STATUS_ORDER.map((status) => (
            <div
              key={status}
              className="flex items-center justify-between rounded-control border border-line bg-canvas px-3 py-2"
            >
              <dt className="flex items-center gap-2 text-caption text-ink-muted">
                <span className={`h-1.5 w-1.5 rounded-full ${STATUS_META[status].dot}`} aria-hidden="true" />
                {STATUS_META[status].label}
              </dt>
              <dd className="text-body text-ink">{hasData ? counts[status] : '—'}</dd>
            </div>
          ))}
        </dl>
      </section>
    </div>
  )
}
