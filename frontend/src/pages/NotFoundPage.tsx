import { FileQuestion } from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import Button from '../components/Button'
import EmptyState from '../components/EmptyState'

export default function NotFoundPage() {
  const navigate = useNavigate()

  return (
    <div className="mx-auto w-full max-w-page px-4 py-8 sm:px-6 sm:py-10">
      <EmptyState
        icon={FileQuestion}
        title="页面不存在"
        description="你访问的地址不存在或已被移除。"
        action={
          <Button onClick={() => navigate('/')} className="w-full sm:w-auto">
            返回首页
          </Button>
        }
      />
    </div>
  )
}
