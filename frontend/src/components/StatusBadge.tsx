import type { AuditStatus } from '../api/client'
import { STATUS_META } from '../constants/status'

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
