import type { CompareDimension, CompareTotal } from '../../api/client'

function formatScore(value: number | null): string {
  return value === null ? '—' : `${value}%`
}

function formatDelta(value: number | null): string {
  if (value === null) return '—'
  return value > 0 ? `+${value}` : `${value}`
}

function deltaClass(value: number | null): string {
  if (value === null) return 'text-ink-muted'
  if (value > 0) return 'text-provided'
  if (value < 0) return 'text-missing'
  return 'text-ink-muted'
}

interface CompareScoreDeltaProps {
  total: CompareTotal
  dimensions: CompareDimension[]
}

export default function CompareScoreDelta({ total, dimensions }: CompareScoreDeltaProps) {
  return (
    <section className="mt-4">
      <div className="rounded-card border border-line bg-surface p-4 shadow-soft sm:p-5">
        <div className="flex flex-wrap items-end justify-between gap-3">
          <div>
            <h2 className="text-section text-ink">总分差值</h2>
            <p className="mt-1 text-caption text-ink-muted">本次与上次的加权信息完整度</p>
          </div>
          <p className={`text-title ${deltaClass(total.delta)}`}>{formatDelta(total.delta)}</p>
        </div>
        <dl className="mt-3 flex flex-wrap gap-x-6 gap-y-2 text-body">
          <div className="flex gap-2">
            <dt className="text-ink-muted">本次</dt>
            <dd className="text-ink">{formatScore(total.current)}</dd>
          </div>
          <div className="flex gap-2">
            <dt className="text-ink-muted">上次</dt>
            <dd className="text-ink">{formatScore(total.prev)}</dd>
          </div>
        </dl>
      </div>

      <div className="mt-3 grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
        {dimensions.map((dimension) => (
          <div key={dimension.key} className="rounded-card border border-line bg-surface p-4 shadow-soft">
            <div className="flex items-start justify-between gap-2">
              <h3 className="text-body font-medium text-ink">{dimension.label}</h3>
              <span className={`text-body font-medium ${deltaClass(dimension.delta)}`}>
                {formatDelta(dimension.delta)}
              </span>
            </div>
            <p className="mt-2 text-caption text-ink-muted">
              本次 {formatScore(dimension.current)} · 上次 {formatScore(dimension.prev)}
            </p>
          </div>
        ))}
      </div>
    </section>
  )
}
