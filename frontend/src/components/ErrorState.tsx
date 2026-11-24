import { AlertTriangle } from 'lucide-react'
import type { ReactNode } from 'react'

interface ErrorStateProps {
  title?: string
  description: string
  action?: ReactNode
}

export default function ErrorState({ title = '出错了', description, action }: ErrorStateProps) {
  return (
    <div role="alert" className="rounded-card border border-line bg-surface p-5 shadow-soft">
      <div className="flex items-start gap-3">
        <span className="mt-0.5 text-missing">
          <AlertTriangle size={18} />
        </span>
        <div className="flex-1">
          <p className="text-body font-medium text-ink">{title}</p>
          <p className="mt-1 text-body text-ink-muted">{description}</p>
          {action && <div className="mt-4">{action}</div>}
        </div>
      </div>
    </div>
  )
}
