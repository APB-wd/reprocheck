import { AlertTriangle } from 'lucide-react'
import type { AuditItem } from '../../api/client'
import StatusBadge from '../StatusBadge'

interface ItemTableProps {
  items: AuditItem[]
  onViewEvidence: (item: AuditItem) => void
}

export default function ItemTable({ items, onViewEvidence }: ItemTableProps) {
  return (
    <section className="mt-6 overflow-hidden rounded-card border border-line bg-surface shadow-soft">
      <div className="flex items-center justify-between gap-3 border-b border-line px-4 py-3">
        <h2 className="text-section text-ink">检查条目</h2>
        <span className="text-caption text-ink-muted">{items.length} 条</span>
      </div>
      <table className="w-full table-fixed border-collapse break-words">
        <thead>
          <tr className="border-b border-line text-left text-caption text-ink-muted">
            <th className="px-4 py-2.5 font-normal">要素名</th>
            <th className="w-24 px-2 py-2.5 font-normal sm:w-32">状态</th>
            <th className="w-28 px-4 py-2.5 text-right font-normal">操作</th>
          </tr>
        </thead>
        <tbody>
          {items.length === 0 ? (
            <tr>
              <td colSpan={3} className="px-4 py-5 text-center text-body text-ink-muted">
                暂无检查条目，完成审计后逐条列出复现要素。
              </td>
            </tr>
          ) : (
            items.map((item, index) => (
              <tr key={`${item.name}-${index}`} className="border-b border-line last:border-b-0">
                <td className="px-4 py-3 text-body text-ink break-words">
                  <span className="break-words">{item.name}</span>
                  {item.verification_status === '证据校验失败' ? (
                    <button
                      type="button"
                      onClick={() => onViewEvidence(item)}
                      className="mt-1 flex items-center gap-1 text-left text-caption text-missing transition hover:underline"
                    >
                      <AlertTriangle size={12} aria-hidden="true" />
                      证据校验失败，查看原因
                    </button>
                  ) : null}
                </td>
                <td className="px-2 py-3">
                  <StatusBadge status={item.status} />
                </td>
                <td className="px-4 py-3 text-right">
                  <button
                    type="button"
                    onClick={() => onViewEvidence(item)}
                    className="inline-flex h-11 items-center rounded-control px-2 text-caption font-medium text-primary transition hover:text-primary-hover"
                  >
                    查看证据
                  </button>
                </td>
              </tr>
            ))
          )}
        </tbody>
      </table>
    </section>
  )
}
