const RAW_BASE = import.meta.env.VITE_API_BASE ?? ''
const BASE = RAW_BASE.replace(/\/+$/, '')

export class ApiError extends Error {
  status: number

  constructor(message: string, status: number) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

async function parseBody(text: string): Promise<unknown> {
  if (!text) return null
  try {
    return JSON.parse(text)
  } catch {
    return null
  }
}

export async function apiGet<T>(path: string): Promise<T> {
  let response: Response
  try {
    response = await fetch(`${BASE}${path}`, { headers: { Accept: 'application/json' } })
  } catch {
    throw new ApiError('无法连接后端服务，请确认 API 已启动或后端地址配置正确。', 0)
  }

  const text = await response.text()
  const data = await parseBody(text)

  if (!response.ok) {
    const detail = (data as { detail?: unknown } | null)?.detail
    throw new ApiError(
      typeof detail === 'string' && detail ? detail : `请求失败（HTTP ${response.status}）`,
      response.status,
    )
  }

  return data as T
}
