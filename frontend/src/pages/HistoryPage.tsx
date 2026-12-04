import { ClipboardList } from 'lucide-react'
import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { ApiError, auditApi, type HistoryItem } from '../api/client'
import Button from '../components/Button'
import EmptyState from '../components/EmptyState'
import ErrorState from '../components/ErrorState'
import { formatDateTime } from '../utils/format'

const HISTORY_LIMIT = 20

function StatusPill({ total }: { total: number | null }) {
  if (total === null) {
    return (
      <span className="inline-flex items-center gap-1.5 rounded-full border border-uncertain px-2 py-0.5 text-caption text-uncertain">
        <span className="h-1.5 w-1.5 rounded-full bg-uncertain" aria-hidden="true" />
        数据不足
      </span>
    )
  }

  return (
    <span className="inline-flex items-center gap-1.5 rounded-full border border-primary px-2 py-0.5 text-caption text-primary">
      <span className="h-1.5 w-1.5 rounded-full bg-primary" aria-hidden="true" />
      已评分
    </span>
  )
}

export default function HistoryPage() {
  const navigate = useNavigate()
  const [records, setRecords] = useState<HistoryItem[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [reloadKey, setReloadKey] = useState(0)

  useEffect(() => {
    let active = true
    setLoading(true)
    setError('')
    auditApi
      .history()
      .then((data) => {
        if (!active) return
        setRecords(data)
        setLoading(false)
      })
      .catch((err: unknown) => {
        if (!active) return
        setRecords([])
        setError(err instanceof ApiError ? err.message : '加载历史记录失败，请稍后重试。')
        setLoading(false)
      })

    return () => {
      active = false
    }
  }, [reloadKey])

  const countText = loading ? '加载中…' : error ? '暂时无法加载' : `共 ${records.length} 条记录`

  return (
    <div className="mx-auto w-full max-w-page px-4 py-8 sm:px-6 sm:py-10">
      <div>
        <h1 className="text-title text-ink">历史记录</h1>
        <p className="mt-1 text-caption text-ink-muted">{countText}</p>
      </div>

      {loading ? (
        <div className="mt-4 rounded-card border border-line bg-surface p-6 text-center text-body text-ink-muted">
          历史记录加载中…
        </div>
      ) : error ? (
        <div className="mt-4">
          <ErrorState
            title="历史记录加载失败"
            description={error}
            action={
              <Button onClick={() => setReloadKey((key) => key + 1)} className="w-full sm:w-auto">
                重新加载
              </Button>
            }
          />
        </div>
      ) : records.length === 0 ? (
        <div className="mt-4 overflow-hidden rounded-card border border-line bg-surface shadow-soft">
          <div className="p-3 sm:p-4">
            <EmptyState
              icon={ClipboardList}
              title="还没有审计记录"
              description="完成第一次审计后，记录会出现在这里。点击记录可回看当时的条目与证据。"
              action={
                <Button onClick={() => navigate('/new')} className="w-full sm:w-auto">
                  新建审计
                </Button>
              }
            />
          </div>
        </div>
      ) : (
        <div className="mt-4 overflow-hidden rounded-card border border-line bg-surface shadow-soft">
          <div className="hidden grid-cols-[1fr_120px_110px_90px_150px] gap-3 border-b border-line px-4 py-2.5 text-caption text-ink-muted md:grid">
            <span>论文标题</span>
            <span>研究领域</span>
            <span>信息完整度</span>
            <span>状态</span>
            <span>审计时间</span>
          </div>

          <ul>
            {records.map((item) => (
              <li key={item.id} className="border-b border-line last:border-b-0">
                <button
                  type="button"
                  onClick={() => navigate(`/report/${item.id}`)}
                  className="w-full px-4 py-3 text-left transition hover:bg-canvas md:grid md:grid-cols-[1fr_120px_110px_90px_150px] md:items-center md:gap-3"
                >
                  <div className="min-w-0">
                    <p className="text-body font-medium text-ink break-words">{item.title}</p>
                    <p className="mt-1 text-caption text-ink-muted md:hidden">
                      {item.domain} · {formatDateTime(item.created_at)}
                    </p>
                  </div>
                  <span className="hidden text-body text-ink-muted break-words md:block">{item.domain}</span>
                  <span className="mt-1 block text-body text-ink md:mt-0">
                    {item.total === null ? '—' : `${item.total}%`}
                  </span>
                  <div className="mt-1 md:mt-0">
                    <StatusPill total={item.total} />
                  </div>
                  <span className="hidden text-caption text-ink-muted md:block">
                    {formatDateTime(item.created_at)}
                  </span>
                </button>
              </li>
            ))}
          </ul>

          <div className="border-t border-line px-4 py-3 text-center text-caption text-ink-muted">
            {records.length >= HISTORY_LIMIT
              ? '仅显示最近 20 条记录'
              : `已显示全部记录（共 ${records.length} 条）`}
          </div>
        </div>
      )}
    </div>
  )
}
