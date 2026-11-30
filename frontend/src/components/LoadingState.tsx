import { Loader2 } from 'lucide-react'

interface LoadingStateProps {
  label?: string
}

export default function LoadingState({ label = '加载中…' }: LoadingStateProps) {
  return (
    <div role="status" aria-live="polite" className="flex flex-col items-center justify-center px-6 py-12 text-center">
      <span className="flex h-12 w-12 items-center justify-center rounded-card bg-primary-soft text-primary">
        <Loader2 size={22} className="animate-spin" />
      </span>
      <p className="mt-4 text-body text-ink-muted">{label}</p>
    </div>
  )
}
