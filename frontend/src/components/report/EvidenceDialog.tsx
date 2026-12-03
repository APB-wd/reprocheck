import { AlertTriangle, X } from 'lucide-react'
import { useEffect, type ReactNode } from 'react'
import type { AuditItem, VerificationStatus } from '../../api/client'
import Button from '../Button'
import StatusBadge from '../StatusBadge'

interface EvidenceDialogProps {
  item: AuditItem | null
  onClose: () => void
}

type VerificationKey = 'pass' | 'fail' | 'pending'

const VERIFICATION_META: Record<VerificationKey, { label: string; text: string; dot: string }> = {
  pass: { label: '通过', text: 'text-provided', dot: 'bg-provided' },
  fail: { label: '证据校验失败', text: 'text-missing', dot: 'bg-missing' },
  pending: { label: '待校验', text: 'text-uncertain', dot: 'bg-uncertain' },
}

function verificationKey(status: VerificationStatus | null): VerificationKey {
  if (status === '通过') return 'pass'
  if (status === '证据校验失败') return 'fail'
  return 'pending'
}

function VerificationBadge({ status }: { status: VerificationStatus | null }) {
  const key = verificationKey(status)
  const meta = VERIFICATION_META[key]

  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full border border-line bg-surface px-2 py-0.5 text-caption ${meta.text}`}
    >
      <span className={`h-1.5 w-1.5 rounded-full ${meta.dot}`} aria-hidden="true" />
      {meta.label}
    </span>
  )
}

/** 只在原文中做精确字符串定位；不匹配时整句不高亮，不做模糊兜底。 */
function locate(text: string, fragment: string): { node: ReactNode; hasFragment: boolean; found: boolean } {
  const needle = fragment.trim()
  if (!needle) return { node: text, hasFragment: false, found: false }

  const index = text.indexOf(needle)
  if (index < 0) return { node: text, hasFragment: true, found: false }

  return {
    node: (
      <>
        {text.slice(0, index)}
        <mark className="rounded-sm bg-amber-100 px-0.5 text-ink">{text.slice(index, index + needle.length)}</mark>
        {text.slice(index + needle.length)}
      </>
    ),
    hasFragment: true,
    found: true,
  }
}

export default function EvidenceDialog({ item, onClose }: EvidenceDialogProps) {
  useEffect(() => {
    if (!item) return
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') onClose()
    }
    window.addEventListener('keydown', onKeyDown)
    document.body.style.overflow = 'hidden'
    return () => {
      window.removeEventListener('keydown', onKeyDown)
      document.body.style.overflow = ''
    }
  }, [item, onClose])

  if (!item) return null

  const key = verificationKey(item.verification_status)
  const failed = key === 'fail'
  const highlighted = locate(item.evidence, item.value)
  const subtitle = failed
    ? '该条引用未通过原文校验，以下为模型给出的引用文本'
    : key === 'pass'
      ? '以下原文来自本次输入，未经改写'
      : '以下为模型给出的引用文本，待人工确认'

  return (
    <div
      className="fixed inset-0 z-30 flex items-center justify-center bg-overlay sm:p-4"
      onMouseDown={(event) => {
        if (event.target === event.currentTarget) onClose()
      }}
    >
      <div
        role="dialog"
        aria-modal="true"
        aria-label="证据详情"
        className="flex h-full max-h-full w-full flex-col overflow-y-auto bg-surface p-5 shadow-soft sm:h-auto sm:max-h-full sm:max-w-lg sm:rounded-card sm:border sm:border-line"
      >
        <div className="flex items-start justify-between gap-3">
          <div className="min-w-0">
            <div className="flex flex-wrap items-center gap-2">
              <h2 className="text-section text-ink break-words">{item.name}</h2>
              <StatusBadge status={item.status} />
            </div>
            <p className="mt-1 text-caption text-ink-muted">{subtitle}</p>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="关闭"
            className="flex h-8 w-8 shrink-0 items-center justify-center rounded-control text-ink-muted transition hover:bg-canvas hover:text-ink"
          >
            <X size={18} />
          </button>
        </div>

        <dl className="mt-4 space-y-2.5">
          <div className="rounded-control border border-line bg-canvas px-3 py-2.5">
            <dt className="text-caption text-ink-muted">句子编号</dt>
            <dd className="mt-1 text-body text-ink break-words">{item.sentence_ids.join('、')}</dd>
          </div>

          <div className="rounded-control border border-line bg-canvas px-3 py-2.5">
            <dt className="text-caption text-ink-muted">原文</dt>
            <dd className="mt-1 text-body text-ink break-words">{highlighted.node}</dd>
          </div>

          <div className="rounded-control border border-line bg-canvas px-3 py-2.5">
            <dt className="text-caption text-ink-muted">高亮片段</dt>
            <dd className="mt-1 text-body break-words">
              {!highlighted.hasFragment ? (
                <span className="text-ink-muted">原文未给出取值</span>
              ) : highlighted.found ? (
                <mark className="rounded-sm bg-amber-100 px-0.5 text-ink">{item.value.trim()}</mark>
              ) : (
                <span className="text-missing">未匹配到原文</span>
              )}
            </dd>
          </div>

          <div className="rounded-control border border-line bg-canvas px-3 py-2.5">
            <dt className="text-caption text-ink-muted">AI 提取结论</dt>
            <dd className="mt-1 text-body text-ink break-words">{item.value || '原文未给出'}</dd>
          </div>

          <div className="rounded-control border border-line bg-canvas px-3 py-2.5">
            <dt className="text-caption text-ink-muted">校验状态</dt>
            <dd className="mt-1 flex flex-wrap items-center gap-2 text-body text-ink">
              <VerificationBadge status={item.verification_status} />
              <span className="text-caption text-ink-muted">语义支持状态：待人工确认</span>
            </dd>
          </div>

          {failed && item.verification_reason ? (
            <div className="rounded-control border border-missing bg-canvas px-3 py-2.5">
              <dt className="flex items-center gap-1 text-caption text-missing">
                <AlertTriangle size={14} aria-hidden="true" />
                失败原因
              </dt>
              <dd className="mt-1 text-body text-ink break-words">{item.verification_reason}</dd>
            </div>
          ) : null}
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
