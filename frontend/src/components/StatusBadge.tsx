import type { AuditStatus } from '../api/client'

export type { AuditStatus }

export const STATUS_META: Record<
  AuditStatus,
  { label: string; text: string; dot: string; border: string }
> = {
  provided: { label: '已提供', text: 'text-provided', dot: 'bg-provided', border: 'border-provided' },
  partial: { label: '部分提供', text: 'text-partial', dot: 'bg-partial', border: 'border-partial' },
  missing: { label: '缺失', text: 'text-missing', dot: 'bg-missing', border: 'border-missing' },
  uncertain: { label: '无法判定', text: 'text-uncertain', dot: 'bg-uncertain', border: 'border-uncertain' },
}

export const STATUS_ORDER: AuditStatus[] = ['provided', 'partial', 'missing', 'uncertain']

export default function StatusBadge({ status }: { status: AuditStatus }) {
  const meta = STATUS_META[status]

  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full border bg-surface px-2 py-0.5 text-caption ${meta.border} ${meta.text}`}
    >
      <span className={`h-1.5 w-1.5 rounded-full ${meta.dot}`} aria-hidden="true" />
      {meta.label}
    </span>
  )
}
