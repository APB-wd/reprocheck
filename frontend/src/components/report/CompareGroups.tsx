import { AlertTriangle, ArrowRight } from 'lucide-react'
import type { CompareCounts, CompareItem, CompareResult } from '../../api/client'
import StatusBadge from '../StatusBadge'

interface GroupCardProps {
  title: string
  description: string
  items: CompareItem[]
  hint?: string
}

function GroupCard({ title, description, items, hint }: GroupCardProps) {
  return (
    <section className="rounded-card border border-line bg-surface p-4 shadow-soft sm:p-5">
      <div className="flex flex-wrap items-baseline justify-between gap-2">
        <h2 className="text-section text-ink">{title}</h2>
        <span className="text-caption text-ink-muted">{items.length} 条</span>
      </div>
      <p className="mt-1 text-caption text-ink-muted">{description}</p>
      {hint ? (
        <p className="mt-2 flex items-center gap-1 text-caption text-partial">
          <AlertTriangle size={12} aria-hidden="true" />
          {hint}
        </p>
      ) : null}

      {items.length === 0 ? (
        <p className="mt-3 text-caption text-ink-muted">本组暂无条目</p>
      ) : (
        <ul className="mt-3 space-y-2">
          {items.map((item, index) => (
            <li
              key={`${item.name}-${index}`}
              className="rounded-control border border-line bg-canvas px-3 py-2"
            >
              <p className="text-body text-ink break-words">{item.name}</p>
              <div className="mt-1.5 flex flex-wrap items-center gap-1.5">
                <StatusBadge status={item.prev_status} />
                <ArrowRight size={12} className="text-ink-muted" aria-hidden="true" />
                <StatusBadge status={item.current_status} />
              </div>
            </li>
          ))}
        </ul>
      )}
    </section>
  )
}

function CountCards({ counts }: { counts: CompareCounts }) {
  const items = [
    { label: '补齐项', value: counts.added_closed },
    { label: '仍然缺失', value: counts.still_missing },
    { label: '新增缺失', value: counts.newly_missing },
  ]

  return (
    <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
      {items.map((item) => (
        <div
          key={item.label}
          className="flex items-center justify-between rounded-card border border-line bg-surface px-4 py-3 shadow-soft"
        >
          <span className="text-caption text-ink-muted">{item.label}</span>
          <span className="text-section text-ink">{item.value}</span>
        </div>
      ))}
    </div>
  )
}

export default function CompareGroups({ compare }: { compare: CompareResult }) {
  if (!compare.detail_available) {
    return (
      <section className="mt-4 space-y-3">
        <div className="rounded-card border border-partial bg-surface p-4 shadow-soft sm:p-5">
          <div className="flex items-start gap-2">
            <AlertTriangle size={18} className="mt-0.5 shrink-0 text-partial" aria-hidden="true" />
            <div className="min-w-0">
              <p className="text-body font-medium text-ink">逐条对比暂不可用</p>
              <p className="mt-1 text-caption text-ink-muted">{compare.note}</p>
              <p className="mt-1 text-caption text-ink-muted">
                名称命中 {compare.match.matched} / {compare.match.current_total}（
                {Math.round(compare.match.ratio * 100)}%）。以下仅展示分数差与计数。
              </p>
            </div>
          </div>
        </div>
        <CountCards counts={compare.counts} />
      </section>
    )
  }

  return (
    <section className="mt-4 space-y-3">
      <GroupCard
        title="补齐项"
        description="上次缺失或部分提供，本次已提供"
        items={compare.added_closed}
      />
      <GroupCard
        title="仍然缺失"
        description="两次审计都缺失"
        items={compare.still_missing}
      />
      <GroupCard
        title="新增缺失"
        description="上次已提供，本次缺失"
        items={compare.newly_missing}
        hint="是否漏贴了材料？"
      />
    </section>
  )
}
