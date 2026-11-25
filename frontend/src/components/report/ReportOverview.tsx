import { STATUS_META, STATUS_ORDER, type AuditStatus } from '../StatusBadge'

export const COUNTS: Record<AuditStatus, number> = {
  provided: 0,
  partial: 0,
  missing: 0,
  uncertain: 0,
}

export default function ReportOverview() {
  return (
    <section className="mt-4 rounded-card border border-line bg-surface p-4 shadow-soft sm:p-6">
      <div className="flex flex-col gap-6 sm:flex-row sm:items-center sm:gap-10">
        <div className="flex flex-col items-center gap-4">
          <div className="relative flex h-36 w-36 items-center justify-center rounded-full border-8 border-line">
            <div className="text-center">
              <p className="text-title text-ink-muted">—</p>
              <p className="text-caption text-ink-muted">信息完整度</p>
            </div>
          </div>
          <div className="grid grid-cols-2 gap-x-4 gap-y-1.5">
            {STATUS_ORDER.map((status) => (
              <span key={status} className="flex items-center gap-1.5 text-caption text-ink-muted">
                <span className={`h-1.5 w-1.5 rounded-full ${STATUS_META[status].dot}`} aria-hidden="true" />
                {STATUS_META[status].label}
              </span>
            ))}
          </div>
        </div>

        <div className="flex-1">
          <h2 className="text-section text-ink">状态分布</h2>
          <p className="mt-3 text-caption text-ink-muted">暂无条目数据</p>
          <dl className="mt-4 grid grid-cols-2 gap-3">
            {STATUS_ORDER.map((status) => (
              <div
                key={status}
                className="flex items-center justify-between rounded-control border border-line bg-canvas px-3 py-2"
              >
                <dt className="flex items-center gap-2 text-caption text-ink-muted">
                  <span className="h-1.5 w-1.5 rounded-full bg-line" aria-hidden="true" />
                  {STATUS_META[status].label}
                </dt>
                <dd className="text-body text-ink-muted">—</dd>
              </div>
            ))}
          </dl>
        </div>
      </div>
    </section>
  )
}
