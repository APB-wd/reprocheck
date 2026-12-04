/**
 * 全站唯一的 HTTP 出口。
 * 页面与组件不得直接调用 fetch，一律经由本模块。
 * 后端地址只从 VITE_API_BASE 读取；此文件内不得出现任何密钥。
 */

const RAW_BASE = import.meta.env.VITE_API_BASE ?? ''
const BASE = RAW_BASE.replace(/\/+$/, '')

export type ApiErrorKind = 'network' | 'timeout' | 'http'

export class ApiError extends Error {
  readonly status: number
  readonly kind: ApiErrorKind

  constructor(message: string, status: number, kind: ApiErrorKind = 'http') {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.kind = kind
  }
}

export type AuditStatus = 'provided' | 'partial' | 'missing' | 'uncertain'
export type Importance = 'high' | 'medium' | 'low'
export type VerificationStatus = '通过' | '证据校验失败'

export interface AuditItem {
  name: string
  value: string
  status: AuditStatus
  importance: Importance
  sentence_ids: string[]
  evidence: string
  verification_status: VerificationStatus | null
  verification_reason: string | null
}

export interface AuditPayload {
  title: string
  domain: string
  caption: string
  method: string
}

export interface AuditCreated {
  id: number
  prompt_version: string
  items: AuditItem[]
  questions: string[]
  suggestions: string[]
}

export interface AuditDetail extends AuditCreated {
  title: string
  domain: string
  created_at: string
  model_name: string
  caption: string
  method: string
  score: Record<string, unknown> | null
}

export interface ScoreCounts {
  provided: number
  partial: number
  missing: number
  uncertain: number
}

export interface ScoreDimension {
  key: string
  label: string
  score: number | null
  valid_count: number
  uncertain_count: number
}

export interface AuditScore {
  total: number | null
  dimensions: ScoreDimension[]
  counts: ScoreCounts
  uncertain_count: number
  insufficient: boolean
}

export type QuestionStatus = 'missing' | 'partial'

export interface AuditQuestion {
  item_name: string
  status: QuestionStatus
  evidence: string
  sentence_ids: string[]
  question: string
}

export interface QuestionsResponse {
  audit_id: number
  round: number
  items: AuditQuestion[]
}

export interface HistoryItem {
  id: number
  title: string
  domain: string
  total: number | null
  created_at: string
}

export interface CompareItem {
  name: string
  prev_status: AuditStatus
  current_status: AuditStatus
}

export interface CompareTotal {
  current: number | null
  prev: number | null
  delta: number | null
}

export interface CompareDimension {
  key: string
  label: string
  current: number | null
  prev: number | null
  delta: number | null
}

export interface CompareCounts {
  added_closed: number
  still_missing: number
  newly_missing: number
}

export interface CompareResult {
  current_id: number
  prev_id: number
  score_delta: {
    total: CompareTotal
    dimensions: CompareDimension[]
  }
  detail_available: boolean
  match: {
    matched: number
    current_total: number
    prev_total: number
    ratio: number
  }
  note: string | null
  counts: CompareCounts
  added_closed: CompareItem[]
  still_missing: CompareItem[]
  newly_missing: CompareItem[]
}

interface RequestOptions {
  timeoutMs?: number
  timeoutMessage?: string
}

function buildUrl(path: string): string {
  return `${BASE}${path.startsWith('/') ? path : `/${path}`}`
}

async function request<T>(path: string, init: RequestInit = {}, options: RequestOptions = {}): Promise<T> {
  const { timeoutMs = 0, timeoutMessage = '请求超时，请重试。' } = options
  const controller = new AbortController()
  const timer = timeoutMs > 0 ? window.setTimeout(() => controller.abort(), timeoutMs) : null

  let response: Response
  try {
    response = await fetch(buildUrl(path), {
      ...init,
      signal: controller.signal,
      headers: { Accept: 'application/json', ...init.headers },
    })
  } catch {
    if (controller.signal.aborted) {
      throw new ApiError(timeoutMessage, 0, 'timeout')
    }
    throw new ApiError('无法连接后端服务，请确认 API 已启动或后端地址配置正确。', 0, 'network')
  } finally {
    if (timer !== null) window.clearTimeout(timer)
  }

  const text = await response.text()
  let data: unknown = null
  if (text) {
    try {
      data = JSON.parse(text)
    } catch {
      data = null
    }
  }

  if (!response.ok) {
    const detail = (data as { detail?: unknown } | null)?.detail
    throw new ApiError(
      typeof detail === 'string' && detail ? detail : `请求失败（HTTP ${response.status}）`,
      response.status,
    )
  }

  return data as T
}

export function apiGet<T>(path: string): Promise<T> {
  return request<T>(path, { method: 'GET' })
}

export const auditApi = {
  create(payload: AuditPayload): Promise<AuditCreated> {
    return request<AuditCreated>(
      '/api/audit',
      {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      },
      { timeoutMs: 60_000, timeoutMessage: '模型响应超时，请重试。' },
    )
  },

  get(id: number): Promise<AuditDetail> {
    return request<AuditDetail>(`/api/audit/${id}`, { method: 'GET' }, {
      timeoutMs: 15_000,
      timeoutMessage: '加载报告超时，请重试。',
    })
  },

  score(id: number): Promise<AuditScore> {
    return request<AuditScore>(`/api/audit/${id}/score`, { method: 'GET' }, {
      timeoutMs: 15_000,
      timeoutMessage: '加载评分超时，请重试。',
    })
  },

  questions(id: number): Promise<QuestionsResponse> {
    return request<QuestionsResponse>(`/api/audit/${id}/questions`, { method: 'GET' }, {
      timeoutMs: 15_000,
      timeoutMessage: '加载追问超时，请重试。',
    })
  },

  regenerateQuestions(id: number): Promise<QuestionsResponse> {
    return request<QuestionsResponse>(
      `/api/audit/${id}/questions/regenerate`,
      { method: 'POST' },
      { timeoutMs: 15_000, timeoutMessage: '重新生成超时，请重试。' },
    )
  },

  history(): Promise<HistoryItem[]> {
    return request<HistoryItem[]>('/api/audit/history', { method: 'GET' }, {
      timeoutMs: 15_000,
      timeoutMessage: '加载历史记录超时，请重试。',
    })
  },

  compare(currentId: number, prevId: number): Promise<CompareResult> {
    return request<CompareResult>(
      `/api/audit/${currentId}/compare/${prevId}`,
      { method: 'GET' },
      { timeoutMs: 15_000, timeoutMessage: '加载对比结果超时，请重试。' },
    )
  },
}
