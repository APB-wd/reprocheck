import { AlertTriangle } from 'lucide-react'
import type { ReactNode } from 'react'

interface ErrorStateProps {
  title?: string
  description: string
  action?: ReactNode
}

export default function ErrorState({ title = '出错了', description, action }: ErrorStateProps) {
  return (
    <div
      role="alert"
      className="flex flex-col items-center justify-center rounded-card border border-line bg-surface px-6 py-12 text-center shadow-soft"
    >
      <span className="flex h-12 w-12 items-center justify-center rounded-card bg-canvas text-missing">
        <AlertTriangle size={22} />
      </span>
      <p className="mt-4 text-section text-ink">{title}</p>
      <p className="mt-1 max-w-md text-body text-ink-muted">{description}</p>
      {action && <div className="mt-6 w-full sm:w-auto">{action}</div>}
    </div>
  )
}
