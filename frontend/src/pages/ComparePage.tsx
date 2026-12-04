import { useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { ApiError, auditApi, type AuditDetail, type CompareResult } from '../api/client'
import Button from '../components/Button'
import ErrorState from '../components/ErrorState'
import CompareGroups from '../components/report/CompareGroups'
import CompareScoreDelta from '../components/report/CompareScoreDelta'
import DisclaimerBar from '../components/report/DisclaimerBar'

export default function ComparePage() {
  const { id, prevId } = useParams<{ id: string; prevId: string }>()
  const navigate = useNavigate()
  const currentId = id === undefined ? null : Number(id)
  const previousId = prevId === undefined ? null : Number(prevId)
  const valid =
    currentId !== null &&
    previousId !== null &&
    Number.isInteger(currentId) &&
    Number.isInteger(previousId) &&
    currentId > 0 &&
    previousId > 0

  const [compare, setCompare] = useState<CompareResult | null>(null)
  const [detail, setDetail] = useState<AuditDetail | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [reloadKey, setReloadKey] = useState(0)

  useEffect(() => {
    if (!valid || currentId === null || previousId === null) {
      setCompare(null)
      setDetail(null)
      setError('对比链接无效。')
      setLoading(false)
      return
    }

    let active = true
    setLoading(true)
    setError('')
    Promise.all([auditApi.compare(currentId, previousId), auditApi.get(currentId)])
      .then(([compareData, detailData]) => {
        if (!active) return
        setCompare(compareData)
        setDetail(detailData)
        setLoading(false)
      })
      .catch((err: unknown) => {
        if (!active) return
        setCompare(null)
        setDetail(null)
        setError(err instanceof ApiError ? err.message : '加载对比结果失败，请稍后重试。')
        setLoading(false)
      })

    return () => {
      active = false
    }
  }, [valid, currentId, previousId, reloadKey])

  const handleRetry = () => {
    if (valid) {
      setReloadKey((key) => key + 1)
      return
    }
    navigate('/history')
  }

  return (
    <>
      <div className="mx-auto w-full max-w-page px-4 pb-28 pt-6 sm:px-6 sm:pt-8">
        <button
          type="button"
          onClick={() => navigate(valid ? `/report/${currentId}` : '/history')}
          className="inline-flex h-11 items-center text-caption font-medium text-primary transition hover:text-primary-hover"
        >
          ← 返回报告
        </button>

        <header className="mt-2">
          <h1 className="text-title text-ink">与上次对比</h1>
          <p className="mt-1 text-caption text-ink-muted break-words">
            {detail ? `${detail.title} · ` : ''}本次 #{currentId ?? '—'} vs 上次 #{previousId ?? '—'}
          </p>
        </header>

        {loading ? (
          <div className="mt-4 rounded-card border border-line bg-surface p-6 text-center text-body text-ink-muted">
            对比结果加载中…
          </div>
        ) : error ? (
          <div className="mt-4">
            <ErrorState
              title="对比加载失败"
              description={error}
              action={
                <Button onClick={handleRetry} className="w-full sm:w-auto">
                  {valid ? '重新加载' : '返回历史'}
                </Button>
              }
            />
          </div>
        ) : compare ? (
          <>
            <section className="mt-4 rounded-card border border-line bg-surface p-4 shadow-soft sm:p-5">
              <h2 className="text-section text-ink">对比说明</h2>
              <p className="mt-2 text-body text-ink">
                这是同一材料补充前后的对比，不是两次独立实验。
              </p>
              <p className="mt-1 text-caption text-ink-muted">
                名称匹配仅去除空格并统一全角半角，不做同义词或模糊匹配。
              </p>
            </section>

            <CompareScoreDelta
              total={compare.score_delta.total}
              dimensions={compare.score_delta.dimensions}
            />
            <CompareGroups compare={compare} />
          </>
        ) : null}
      </div>

      <DisclaimerBar />
    </>
  )
}
