import { useNavigate } from 'react-router-dom'
import type { HistoryItem } from '../../api/client'
import Button from '../Button'

interface CompareEntryProps {
  currentId: number
  previous: HistoryItem | null
}

export default function CompareEntry({ currentId, previous }: CompareEntryProps) {
  const navigate = useNavigate()

  if (!previous) return null

  return (
    <section className="mt-4 flex flex-wrap items-center justify-between gap-3 rounded-card border border-primary bg-primary-soft px-4 py-3">
      <div className="min-w-0">
        <p className="text-body font-medium text-ink">存在同标题的历史审计</p>
        <p className="mt-0.5 text-caption text-ink-muted">
          可与上次记录 #{previous.id}（
          {previous.total === null ? '数据不足' : `${previous.total}%`}）对比，查看补齐项与新增缺失
        </p>
      </div>
      <Button
        onClick={() => navigate(`/report/${currentId}/compare/${previous.id}`)}
        className="w-full sm:w-auto"
      >
        与上次对比
      </Button>
    </section>
  )
}
