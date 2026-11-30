import { X } from 'lucide-react'
import { useEffect } from 'react'
import Button from '../Button'

interface EvidenceDialogProps {
  open: boolean
  onClose: () => void
}

const FIELDS = [
  { label: '句子编号', value: '—' },
  { label: '原文', value: '暂无内容' },
  { label: '高亮片段', value: '—' },
  { label: 'AI 提取结论', value: '—' },
  { label: '语义支持状态', value: '待人工确认' },
]

export default function EvidenceDialog({ open, onClose }: EvidenceDialogProps) {
  useEffect(() => {
    if (!open) return
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') onClose()
    }
    window.addEventListener('keydown', onKeyDown)
    document.body.style.overflow = 'hidden'
    return () => {
      window.removeEventListener('keydown', onKeyDown)
      document.body.style.overflow = ''
    }
  }, [open, onClose])

  if (!open) return null

  return (
    <div
      className="fixed inset-0 z-30 flex items-center justify-center bg-overlay p-4"
      onMouseDown={(event) => {
        if (event.target === event.currentTarget) onClose()
      }}
    >
      <div
        role="dialog"
        aria-modal="true"
        aria-label="证据详情"
        className="max-h-full w-full max-w-lg overflow-y-auto rounded-card border border-line bg-surface p-5 shadow-soft"
      >
        <div className="flex items-start justify-between gap-3">
          <div>
            <h2 className="text-section text-ink">证据详情</h2>
            <p className="mt-1 text-caption text-ink-muted">条目接入后在此展示原文与校验结果</p>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="关闭"
            className="flex h-8 w-8 items-center justify-center rounded-control text-ink-muted transition hover:bg-canvas hover:text-ink"
          >
            <X size={18} />
          </button>
        </div>

        <dl className="mt-4 space-y-2.5">
          {FIELDS.map((field) => (
            <div key={field.label} className="rounded-control border border-line bg-canvas px-3 py-2.5">
              <dt className="text-caption text-ink-muted">{field.label}</dt>
              <dd className="mt-1 text-body text-ink break-words">{field.value}</dd>
            </div>
          ))}
        </dl>

        <div className="mt-5 flex justify-end">
          <Button variant="secondary" onClick={onClose} className="w-full sm:w-auto">
            关闭
          </Button>
        </div>
      </div>
    </div>
  )
}
