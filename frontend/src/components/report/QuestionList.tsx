import { MessageCircleQuestion } from 'lucide-react'
import { useEffect, useState } from 'react'
import { ApiError, auditApi, type AuditQuestion, type QuestionsResponse } from '../../api/client'
import { STATUS_META } from '../../constants/status'
import Button from '../Button'
import EmptyState from '../EmptyState'
import QuestionCard from './QuestionCard'

type QuestionFilter = 'all' | 'missing' | 'partial'

const FILTERS: { value: QuestionFilter; label: string }[] = [
  { value: 'all', label: '全部' },
  { value: 'missing', label: STATUS_META.missing.label },
  { value: 'partial', label: STATUS_META.partial.label },
]

async function copyText(text: string): Promise<boolean> {
  try {
    await navigator.clipboard.writeText(text)
    return true
  } catch {
    try {
      const area = document.createElement('textarea')
      area.value = text
      area.style.position = 'fixed'
      area.style.opacity = '0'
      document.body.appendChild(area)
      area.select()
      const ok = document.execCommand('copy')
      document.body.removeChild(area)
      return ok
    } catch {
      return false
    }
  }
}

interface QuestionListProps {
  auditId: number | null
}

export default function QuestionList({ auditId }: QuestionListProps) {
  const [data, setData] = useState<QuestionsResponse | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [actionError, setActionError] = useState('')
  const [regenerating, setRegenerating] = useState(false)
  const [filter, setFilter] = useState<QuestionFilter>('all')
  const [copiedKey, setCopiedKey] = useState<string | null>(null)
  const [reloadKey, setReloadKey] = useState(0)

  useEffect(() => {
    if (auditId === null) {
      setData(null)
      return
    }

    let active = true
    setLoading(true)
    setError('')
    auditApi
      .questions(auditId)
      .then((response) => {
        if (!active) return
        setData(response)
        setLoading(false)
      })
      .catch((err: unknown) => {
        if (!active) return
        setData(null)
        setError(err instanceof ApiError ? err.message : '加载追问失败，请稍后重试。')
        setLoading(false)
      })

    return () => {
      active = false
    }
  }, [auditId, reloadKey])

  const items = data?.items ?? []
  const filtered = filter === 'all' ? items : items.filter((item) => item.status === filter)
  const missingCount = items.filter((item) => item.status === 'missing').length
  const partialCount = items.filter((item) => item.status === 'partial').length

  const markCopied = (key: string) => {
    setCopiedKey(key)
    window.setTimeout(() => setCopiedKey(null), 1500)
  }

  const handleCopy = async (question: AuditQuestion, key: string) => {
    setActionError('')
    const ok = await copyText(question.question)
    if (ok) {
      markCopied(key)
    } else {
      setActionError('复制失败，请手动选择文本复制。')
    }
  }

  const handleCopyAll = async () => {
    if (filtered.length === 0) return
    setActionError('')
    const ok = await copyText(filtered.map((item) => item.question).join('\n'))
    if (ok) {
      markCopied('all')
    } else {
      setActionError('复制失败，请手动选择文本复制。')
    }
  }

  const handleRegenerate = async () => {
    if (auditId === null) return
    setRegenerating(true)
    setActionError('')
    try {
      const response = await auditApi.regenerateQuestions(auditId)
      setData(response)
      setCopiedKey(null)
    } catch (err: unknown) {
      setActionError(err instanceof ApiError ? err.message : '重新生成失败，请稍后重试。')
    } finally {
      setRegenerating(false)
    }
  }

  return (
    <section className="mt-6">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h2 className="text-section text-ink">作者追问清单</h2>
          <p className="mt-1 text-caption text-ink-muted">
            基于缺失与部分提供的条目生成，均绑定原文依据
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <Button variant="secondary" onClick={handleCopyAll} disabled={filtered.length === 0}>
            {copiedKey === 'all' ? '已复制全部' : '复制全部'}
          </Button>
          <Button
            variant="secondary"
            onClick={handleRegenerate}
            disabled={auditId === null || loading || regenerating}
          >
            {regenerating ? '生成中…' : '重新生成'}
          </Button>
        </div>
      </div>

      {loading ? (
        <div className="mt-3 rounded-card border border-line bg-surface p-6 text-center text-body text-ink-muted">
          追问加载中…
        </div>
      ) : error ? (
        <div className="mt-3 rounded-card border border-line bg-surface p-6 text-center">
          <p className="text-body text-ink">{error}</p>
          <Button variant="secondary" className="mt-4" onClick={() => setReloadKey((key) => key + 1)}>
            重新加载
          </Button>
        </div>
      ) : items.length === 0 ? (
        <div className="mt-3">
          <EmptyState
            icon={MessageCircleQuestion}
            title="暂无可生成的追问"
            description="输入中没有缺失或部分提供的条目，或条目缺少可绑定的原文依据。"
          />
        </div>
      ) : (
        <>
          <div className="mt-3 flex flex-wrap items-center justify-between gap-2">
            <div role="group" aria-label="按状态筛选追问" className="flex flex-wrap gap-2">
              {FILTERS.map((option) => {
                const active = option.value === filter
                const count =
                  option.value === 'all'
                    ? items.length
                    : option.value === 'missing'
                      ? missingCount
                      : partialCount
                return (
                  <button
                    key={option.value}
                    type="button"
                    aria-pressed={active}
                    onClick={() => setFilter(option.value)}
                    className={`inline-flex h-11 items-center gap-1.5 rounded-full border px-3 text-caption transition ${
                      active
                        ? 'border-primary bg-primary-soft text-primary'
                        : 'border-line bg-surface text-ink-muted hover:border-ink-muted hover:text-ink'
                    }`}
                  >
                    {option.label}
                    <span className={active ? 'text-primary' : 'text-ink-muted'}>{count}</span>
                  </button>
                )
              })}
            </div>
            <p className="text-caption text-ink-muted">
              共 {items.length} 条追问 · 第 {(data?.round ?? 0) + 1} 版
            </p>
          </div>

          {actionError ? <p className="mt-2 text-caption text-missing">{actionError}</p> : null}

          {filtered.length === 0 ? (
            <div className="mt-3 rounded-card border border-line bg-surface p-6 text-center text-body text-ink-muted">
              当前筛选下暂无追问。
              <button
                type="button"
                onClick={() => setFilter('all')}
                className="ml-1 text-primary transition hover:text-primary-hover"
              >
                查看全部
              </button>
            </div>
          ) : (
            <div className="mt-3 space-y-3">
              {filtered.map((item, index) => {
                const key = `${item.item_name}-${index}`
                return (
                  <QuestionCard
                    key={key}
                    question={item}
                    copied={copiedKey === key}
                    onCopy={() => handleCopy(item, key)}
                  />
                )
              })}
            </div>
          )}
        </>
      )}
    </section>
  )
}
