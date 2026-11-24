import { FileText } from 'lucide-react'
import { useLocation, useNavigate } from 'react-router-dom'
import Button from '../components/Button'
import EmptyState from '../components/EmptyState'

export default function ReportPage() {
  const navigate = useNavigate()
  const location = useLocation()
  const cameFromNewAudit =
    (location.state as { source?: string } | null)?.source === 'new-audit'

  return (
    <div className="mx-auto w-full max-w-page px-4 py-8 sm:px-6 sm:py-10">
      <h1 className="text-title text-ink">审计报告</h1>
      <p className="mt-1 text-body text-ink-muted">
        {cameFromNewAudit
          ? '已从新建审计页进入。本轮未调用任何接口，因此没有审计结果。'
          : '本页用于展示单次审计结果，当前未加载任何数据。'}
      </p>

      <div className="mt-6">
        <EmptyState
          icon={FileText}
          title="审计结果将在下一阶段接入"
          description="这里会展示条目状态、原文证据、完整度评分与作者追问清单。"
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
