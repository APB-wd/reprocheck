import { useEffect, useMemo, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { ApiError, auditApi, type AuditDetail, type AuditItem, type AuditScore, type AuditStatus, type HistoryItem } from '../api/client'
import Button from '../components/Button'
import ErrorState from '../components/ErrorState'
import CompareEntry from '../components/report/CompareEntry'
import DisclaimerBar from '../components/report/DisclaimerBar'
import EvidenceDialog from '../components/report/EvidenceDialog'
import ItemTable from '../components/report/ItemTable'
import QuestionList from '../components/report/QuestionList'
import ReportHeader from '../components/report/ReportHeader'
import ReportOverview from '../components/report/ReportOverview'
import ReportSkeleton from '../components/report/ReportSkeleton'
import { STATUS_ORDER } from '../constants/status'

const EMPTY_COUNTS: Record<AuditStatus, number> = { provided: 0, partial: 0, missing: 0, uncertain: 0 }

function buildCounts(items: AuditItem[]): Record<AuditStatus, number> {
  const counts: Record<AuditStatus, number> = { ...EMPTY_COUNTS }
  for (const item of items) counts[item.status] += 1

  const total = STATUS_ORDER.reduce((sum, status) => sum + counts[status], 0)
  if (total !== items.length) {
    throw new Error(`状态计数与条目总数不一致：${total} ≠ ${items.length}`)
  }
  return counts
}

export default function ReportPage() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const numericId = id === undefined ? null : Number(id)
  const validId = numericId !== null && Number.isInteger(numericId) && numericId > 0

  const [detail, setDetail] = useState<AuditDetail | null>(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const [reloadKey, setReloadKey] = useState(0)
  const [evidenceItem, setEvidenceItem] = useState<AuditItem | null>(null)
  const [score, setScore] = useState<AuditScore | null>(null)
  const [scoreError, setScoreError] = useState('')
  const [scoreLoading, setScoreLoading] = useState(false)
  const [previousRecord, setPreviousRecord] = useState<HistoryItem | null>(null)

  useEffect(() => {
    if (numericId === null) return
    if (!validId) {
      setDetail(null)
      setError('报告不存在或链接无效。')
      setLoading(false)
      return
    }

    let active = true
    setLoading(true)
    setError('')
    auditApi
      .get(numericId)
      .then((data) => {
        if (!active) return
        setDetail(data)
        setLoading(false)
      })
      .catch((err: unknown) => {
        if (!active) return
        setDetail(null)
        setError(err instanceof ApiError ? err.message : '加载报告失败，请稍后重试。')
        setLoading(false)
      })

    return () => {
      active = false
    }
  }, [numericId, validId, reloadKey])

  useEffect(() => {
    if (numericId === null || !validId) return

    let active = true
    setScoreLoading(true)
    setScoreError('')
    auditApi
      .score(numericId)
      .then((data) => {
        if (!active) return
        setScore(data)
        setScoreLoading(false)
      })
      .catch((err: unknown) => {
        if (!active) return
        setScore(null)
        setScoreError(err instanceof ApiError ? err.message : '评分加载失败，请稍后重试。')
        setScoreLoading(false)
      })

    return () => {
      active = false
    }
  }, [numericId, validId, reloadKey])

  useEffect(() => {
    if (!detail) {
      setPreviousRecord(null)
      return
    }

    let active = true
    auditApi
      .history()
      .then((records) => {
        if (!active) return
        const previous = records.find((item) => item.title === detail.title && item.id < detail.id)
        setPreviousRecord(previous ?? null)
      })
      .catch(() => {
        if (active) setPreviousRecord(null)
      })

    return () => {
      active = false
    }
  }, [detail])

  const counts = useMemo(() => (detail ? buildCounts(detail.items) : undefined), [detail])

  const handleRetry = () => {
    if (validId) {
      setReloadKey((key) => key + 1)
      return
    }
    navigate('/')
  }

  return (
    <>
      <div className="mx-auto w-full max-w-page px-4 pb-28 pt-6 sm:px-6 sm:pt-8">
        {loading ? (
          <>
            <ReportHeader />
            <ReportSkeleton />
          </>
        ) : error ? (
          <ErrorState
            title="报告加载失败"
            description={error}
            action={
              <Button onClick={handleRetry} className="w-full sm:w-auto">
                {validId ? '重新加载' : '返回首页'}
              </Button>
            }
          />
        ) : (
          <>
            <ReportHeader
              title={detail?.title}
              domain={detail?.domain}
              createdAt={detail?.created_at}
              itemCount={detail?.items.length}
            />
            <CompareEntry currentId={detail?.id ?? 0} previous={previousRecord} />
            <ReportOverview
              counts={counts}
              score={score}
              scoreLoading={scoreLoading}
              scoreError={scoreError}
            />
            <ItemTable
              items={detail?.items ?? []}
              counts={counts ?? EMPTY_COUNTS}
              onViewEvidence={setEvidenceItem}
            />
            <QuestionList auditId={validId ? numericId : null} />
          </>
        )}
      </div>

      <EvidenceDialog item={evidenceItem} onClose={() => setEvidenceItem(null)} />
      <DisclaimerBar />
    </>
  )
}
