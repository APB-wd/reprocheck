import type { LucideIcon } from 'lucide-react'
import type { ReactNode } from 'react'

interface EmptyStateProps {
  icon: LucideIcon
  title: string
  description?: string
  action?: ReactNode
}

export default function EmptyState({ icon: Icon, title, description, action }: EmptyStateProps) {
  return (
    <div className="flex flex-col items-center justify-center rounded-card border border-dashed border-line bg-surface px-6 py-12 text-center">
      <span className="flex h-12 w-12 items-center justify-center rounded-card bg-primary-soft text-primary">
        <Icon size={22} />
      </span>
      <p className="mt-4 text-section text-ink">{title}</p>
      {description && <p className="mt-1 max-w-md text-body text-ink-muted">{description}</p>}
      {action && <div className="mt-6 w-full sm:w-auto">{action}</div>}
    </div>
  )
}
