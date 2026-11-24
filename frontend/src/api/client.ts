/**
 * 全站唯一的 HTTP 出口。
 * 页面与组件不得直接调用 fetch，一律经由本模块。
 * 后端地址只从 VITE_API_BASE 读取；此文件内不得出现任何密钥。
 */

const RAW_BASE = import.meta.env.VITE_API_BASE ?? ''
const BASE = RAW_BASE.replace(/\/+$/, '')

export class ApiError extends Error {
  readonly status: number

  constructor(message: string, status: number) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

function buildUrl(path: string): string {
  return `${BASE}${path.startsWith('/') ? path : `/${path}`}`
}

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  let response: Response
  try {
    response = await fetch(buildUrl(path), {
      ...init,
      headers: { Accept: 'application/json', ...init.headers },
    })
  } catch {
    throw new ApiError('无法连接后端服务，请确认 API 已启动或后端地址配置正确。', 0)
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
