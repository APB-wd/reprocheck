import { Eraser, Play } from 'lucide-react'
import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import Button from '../components/Button'
import CharCountTextarea from '../components/CharCountTextarea'
import ConfirmDialog from '../components/ConfirmDialog'

const DOMAINS = ['材料科学', '计算机科学', '物理实验', '其他'] as const

export default function NewAuditPage() {
  const navigate = useNavigate()
  const [title, setTitle] = useState('')
  const [domain, setDomain] = useState('')
  const [caption, setCaption] = useState('')
  const [method, setMethod] = useState('')
  const [confirmOpen, setConfirmOpen] = useState(false)

  const missingFields = useMemo(() => {
    const list: string[] = []
    if (!title.trim()) list.push('论文标题')
    if (!domain) list.push('研究领域')
    if (!caption.trim()) list.push('图注')
    return list
  }, [title, domain, caption])

  const canSubmit = missingFields.length === 0

  const handleSubmit = () => {
    if (!canSubmit) return
    navigate('/report', { state: { source: 'new-audit' } })
  }

  const handleClear = () => {
    setTitle('')
    setDomain('')
    setCaption('')
    setMethod('')
    setConfirmOpen(false)
  }

  return (
    <div className="mx-auto w-full max-w-page px-4 py-8 sm:px-6 sm:py-10">
      <h1 className="text-title text-ink">新建审计</h1>
      <p className="mt-1 text-body text-ink-muted">填写图注与实验方法，检查复现所需的信息是否写清。</p>

      <div className="mt-6 space-y-5 rounded-card border border-line bg-surface p-5 shadow-soft sm:p-6">
        <div>
          <label htmlFor="paper-title" className="text-body font-medium text-ink">
            论文标题<span className="ml-1 text-ink-muted">*</span>
          </label>
          <input
            id="paper-title"
            value={title}
            onChange={(event) => setTitle(event.target.value)}
            placeholder="请输入论文标题"
            className="mt-2 h-11 w-full rounded-control border border-line bg-surface px-3 text-body text-ink outline-none transition placeholder:text-ink-muted focus:border-primary focus:ring-2 focus:ring-primary-soft"
          />
        </div>

        <div>
          <label htmlFor="domain" className="text-body font-medium text-ink">
            研究领域<span className="ml-1 text-ink-muted">*</span>
          </label>
          <select
            id="domain"
            value={domain}
            onChange={(event) => setDomain(event.target.value)}
            className="mt-2 h-11 w-full rounded-control border border-line bg-surface px-3 text-body text-ink outline-none transition focus:border-primary focus:ring-2 focus:ring-primary-soft"
          >
            <option value="" disabled>
              请选择研究领域
            </option>
            {DOMAINS.map((item) => (
              <option key={item} value={item}>
                {item}
              </option>
            ))}
          </select>
        </div>

        <CharCountTextarea
          label="图注"
          value={caption}
          onChange={setCaption}
          softLimit={2000}
          rows={5}
          required
          placeholder="粘贴论文中的图注原文"
        />

        <CharCountTextarea
          label="实验方法"
          value={method}
          onChange={setMethod}
          softLimit={4000}
          rows={8}
          placeholder="粘贴与这张图相关的实验方法段落（选填）"
        />
      </div>

      <div className="mt-6 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <p className="text-caption text-ink-muted" aria-live="polite">
          {canSubmit ? '信息已填写完整，可以开始审计。' : `还需填写：${missingFields.join('、')}`}
        </p>
        <div className="flex flex-col gap-3 sm:flex-row">
          <Button
            variant="secondary"
            onClick={() => setConfirmOpen(true)}
            className="w-full sm:w-auto"
          >
            <Eraser size={16} />
            清空
          </Button>
          <Button onClick={handleSubmit} disabled={!canSubmit} className="w-full sm:w-auto">
            <Play size={16} />
            开始审计
          </Button>
        </div>
      </div>

      <ConfirmDialog
        open={confirmOpen}
        title="清空已填写的内容？"
        description="论文标题、研究领域、图注与实验方法都会被清空，且无法恢复。"
        confirmLabel="确认清空"
        onConfirm={handleClear}
        onCancel={() => setConfirmOpen(false)}
      />
    </div>
  )
}
