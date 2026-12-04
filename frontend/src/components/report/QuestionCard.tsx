import { Check, Copy } from 'lucide-react'
import type { AuditQuestion } from '../../api/client'
import StatusBadge from '../StatusBadge'

interface QuestionCardProps {
  question: AuditQuestion
  copied: boolean
  onCopy: () => void
}

export default function QuestionCard({ question, copied, onCopy }: QuestionCardProps) {
  return (
    <article className="rounded-card border border-line bg-surface p-4 shadow-soft">
      <div className="flex flex-wrap items-center gap-2">
        <StatusBadge status={question.status} />
        <h3 className="min-w-0 text-body font-medium text-ink break-words">{question.item_name}</h3>
      </div>

      <p className="mt-2 text-body text-ink break-words">{question.question}</p>

      <div className="mt-3 rounded-control border border-line bg-canvas px-3 py-2">
        <p className="text-caption text-ink-muted">
          原文依据 · {question.sentence_ids.join('、')}
        </p>
        <p className="mt-1 text-caption text-ink break-words">{question.evidence}</p>
      </div>

      <div className="mt-3 flex justify-end">
        <button
          type="button"
          onClick={onCopy}
          className="inline-flex h-11 items-center gap-1.5 rounded-control px-2 text-caption font-medium text-primary transition hover:text-primary-hover"
        >
          {copied ? <Check size={14} aria-hidden="true" /> : <Copy size={14} aria-hidden="true" />}
          {copied ? '已复制' : '复制问题'}
        </button>
      </div>
    </article>
  )
}
