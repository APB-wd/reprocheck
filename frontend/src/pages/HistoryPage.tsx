import { ClipboardList } from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import Button from '../components/Button'
import EmptyState from '../components/EmptyState'

export default function HistoryPage() {
  const navigate = useNavigate()

  return (
    <div className="mx-auto w-full max-w-page px-4 py-8 sm:px-6 sm:py-10">
      <div>
        <h1 className="text-title text-ink">历史记录</h1>
        <p className="mt-1 text-caption text-ink-muted">共 0 条记录</p>
      </div>

      <div className="mt-4 overflow-hidden rounded-card border border-line bg-surface shadow-soft">
        <div className="hidden grid-cols-[1fr_120px_100px_150px] gap-3 border-b border-line px-4 py-2.5 text-caption text-ink-muted sm:grid">
          <span>论文标题</span>
          <span>研究领域</span>
          <span>完整度</span>
          <span>审计时间</span>
        </div>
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
    </div>
  )
}
