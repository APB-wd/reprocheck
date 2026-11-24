import { useId } from 'react'

interface CharCountTextareaProps {
  label: string
  value: string
  onChange: (value: string) => void
  softLimit: number
  placeholder?: string
  required?: boolean
  rows?: number
}

export default function CharCountTextarea({
  label,
  value,
  onChange,
  softLimit,
  placeholder,
  required = false,
  rows = 5,
}: CharCountTextareaProps) {
  const id = useId()
  const overLimit = value.length > softLimit

  return (
    <div>
      <div className="flex items-baseline justify-between gap-3">
        <label htmlFor={id} className="text-body font-medium text-ink">
          {label}
          {required && <span className="ml-1 text-ink-muted">*</span>}
        </label>
        <span
          className={`text-caption ${overLimit ? 'text-partial' : 'text-ink-muted'}`}
          aria-live="polite"
        >
          {value.length} / {softLimit} 字{overLimit ? '，已超出建议长度' : ''}
        </span>
      </div>
      <textarea
        id={id}
        value={value}
        rows={rows}
        placeholder={placeholder}
        onChange={(event) => onChange(event.target.value)}
        className="mt-2 w-full resize-y rounded-control border border-line bg-surface px-3 py-2.5 text-body text-ink outline-none transition placeholder:text-placeholder focus:border-primary focus:ring-2 focus:ring-primary-soft"
      />
    </div>
  )
}
