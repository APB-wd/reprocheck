import { Component, type ReactNode } from 'react'

interface ChartCardProps {
  title: string
  description?: string
  heightClass: string
  empty?: boolean
  emptyText?: string
  emptyContent?: ReactNode
  children?: ReactNode
}

interface BoundaryState {
  failed: boolean
}

class ChartBoundary extends Component<{ fallback: ReactNode; children: ReactNode }, BoundaryState> {
  state: BoundaryState = { failed: false }

  static getDerivedStateFromError(): BoundaryState {
    return { failed: true }
  }

  render() {
    if (this.state.failed) return this.props.fallback
    return this.props.children
  }
}

export default function ChartCard({
  title,
  description,
  heightClass,
  empty = false,
  emptyText = '暂无数据',
  emptyContent,
  children,
}: ChartCardProps) {
  const emptyBox = (
    <div className="flex h-full items-center justify-center rounded-control border border-dashed border-line px-4 text-center text-body text-ink-muted">
      {emptyText}
    </div>
  )

  return (
    <section className="min-w-0 rounded-card border border-line bg-surface p-4 shadow-soft sm:p-5">
      <h2 className="text-section text-ink">{title}</h2>
      {description ? <p className="mt-1 text-caption text-ink-muted">{description}</p> : null}
      <div className={`mt-3 w-full ${heightClass}`}>
        {empty ? (
          (emptyContent ?? emptyBox)
        ) : (
          <ChartBoundary fallback={emptyBox}>{children}</ChartBoundary>
        )}
      </div>
    </section>
  )
}
