import { MessageCircleQuestion } from 'lucide-react'
import Button from '../Button'
import EmptyState from '../EmptyState'

export default function QuestionList() {
  return (
    <section className="mt-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h2 className="text-section text-ink">作者追问清单</h2>
        <div className="flex flex-wrap items-center gap-2">
          <select
            disabled
            aria-label="按状态筛选"
            className="h-11 rounded-control border border-line bg-surface px-3 text-caption text-ink-muted disabled:cursor-not-allowed disabled:opacity-50"
          >
            <option>全部状态</option>
          </select>
          <Button variant="secondary" disabled>
            复制全部
          </Button>
          <Button variant="secondary" disabled>
            重新生成
          </Button>
        </div>
      </div>

      <div className="mt-3 rounded-card border border-line bg-surface p-3 shadow-soft sm:p-4">
        <EmptyState
          icon={MessageCircleQuestion}
          title="追问清单待接入"
          description="追问清单将在下一阶段接入，本次结果暂不展示。"
        />
      </div>
    </section>
  )
}
