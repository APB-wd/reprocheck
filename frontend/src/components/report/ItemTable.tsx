interface ItemTableProps {
  onPreviewEvidence: () => void
}

export default function ItemTable({ onPreviewEvidence }: ItemTableProps) {
  return (
    <section className="mt-6 overflow-hidden rounded-card border border-line bg-surface shadow-soft">
      <div className="flex items-center justify-between gap-3 border-b border-line px-4 py-3">
        <h2 className="text-section text-ink">检查条目</h2>
        <div className="flex items-center gap-3">
          <span className="text-caption text-ink-muted">0 条</span>
          {import.meta.env.DEV && (
            <button
              type="button"
              onClick={onPreviewEvidence}
              className="inline-flex h-11 items-center rounded-control px-2 text-caption font-medium text-primary transition hover:text-primary-hover"
            >
              预览证据弹窗
            </button>
          )}
        </div>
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
          <tr>
            <td colSpan={3} className="px-4 py-5 text-center text-body text-ink-muted">
              暂无检查条目，完成审计后逐条列出复现要素。
            </td>
          </tr>
        </tbody>
      </table>
    </section>
  )
}
