import type { AuditStatus, VerificationStatus } from '../api/client'

export interface StatusMeta {
  label: string
  text: string
  dot: string
  border: string
}

/** 四类审计状态的唯一色值与文案来源，组件不得另写。 */
export const STATUS_META: Record<AuditStatus, StatusMeta> = {
  provided: { label: '已提供', text: 'text-provided', dot: 'bg-provided', border: 'border-provided' },
  partial: { label: '部分提供', text: 'text-partial', dot: 'bg-partial', border: 'border-partial' },
  missing: { label: '缺失', text: 'text-missing', dot: 'bg-missing', border: 'border-missing' },
  uncertain: { label: '无法判定', text: 'text-uncertain', dot: 'bg-uncertain', border: 'border-uncertain' },
}

export const STATUS_ORDER: AuditStatus[] = ['provided', 'partial', 'missing', 'uncertain']

export type StatusFilter = 'all' | AuditStatus

export const STATUS_FILTERS: { value: StatusFilter; label: string }[] = [
  { value: 'all', label: '全部' },
  ...STATUS_ORDER.map((status) => ({ value: status, label: STATUS_META[status].label })),
]

export type VerificationKey = 'pass' | 'fail' | 'pending'

export const VERIFICATION_META: Record<VerificationKey, { label: string; text: string; dot: string }> = {
  pass: { label: '通过', text: 'text-provided', dot: 'bg-provided' },
  fail: { label: '证据校验失败', text: 'text-missing', dot: 'bg-missing' },
  pending: { label: '待校验', text: 'text-uncertain', dot: 'bg-uncertain' },
}

export function verificationKey(status: VerificationStatus | null): VerificationKey {
  if (status === '通过') return 'pass'
  if (status === '证据校验失败') return 'fail'
  return 'pending'
}

/** ECharts 不能直接消费 Tailwind 类名，统一从 CSS 变量读取状态色。 */
export const STATUS_COLOR_VARS: Record<AuditStatus, string> = {
  provided: '--color-provided',
  partial: '--color-partial',
  missing: '--color-missing',
  uncertain: '--color-uncertain',
}

export function readColorToken(variable: string): string {
  return getComputedStyle(document.documentElement).getPropertyValue(variable).trim()
}
