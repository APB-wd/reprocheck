import { Loader2 } from 'lucide-react'

interface LoadingStateProps {
  label?: string
}

export default function LoadingState({ label = '加载中…' }: LoadingStateProps) {
  return (
    <div role="status" className="flex items-center justify-center gap-2 py-10 text-body text-ink-muted">
      <Loader2 size={18} className="animate-spin text-primary" />
      <span>{label}</span>
    </div>
  )
}
