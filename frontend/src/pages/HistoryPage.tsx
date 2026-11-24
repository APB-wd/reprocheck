import { History } from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import Button from '../components/Button'
import EmptyState from '../components/EmptyState'

export default function HistoryPage() {
  const navigate = useNavigate()

  return (
    <div className="mx-auto w-full max-w-page px-4 py-8 sm:px-6 sm:py-10">
      <h1 className="text-title text-ink">历史记录</h1>
      <p className="mt-1 text-body text-ink-muted">这里会列出已保存的审计记录。</p>

      <div className="mt-6">
        <EmptyState
          icon={History}
          title="还没有历史记录"
          description="完成第一次审计后，记录会出现在这里。"
          action={
            <Button onClick={() => navigate('/')} className="w-full sm:w-auto">
              返回首页
            </Button>
          }
        />
      </div>
    </div>
  )
}
