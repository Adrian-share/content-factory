import axios from 'axios'
import type { Entry, StatsSummary, ApiResponse } from './types'

const api = axios.create({ baseURL: '/api' })

export async function fetchEntries(params?: {
  date?: string
  source?: string
  priority?: number
}): Promise<Entry[]> {
  const res = await api.get<ApiResponse<Entry[]>>('/entries', { params })
  return res.data.data
}

export async function updatePriority(id: string, priority: number): Promise<Entry> {
  const res = await api.patch<ApiResponse<Entry>>('/entries/priority', { id, priority })
  return res.data.data
}

export async function fetchStats(): Promise<StatsSummary> {
  const res = await api.get<ApiResponse<StatsSummary>>('/stats/summary')
  return res.data.data
}

export async function triggerCollect(): Promise<{ run_id: string; status: string }> {
  const res = await api.post<ApiResponse<{ run_id: string; status: string }>>('/collect')
  return res.data.data
}

// 分析条目
export async function analyzeEntry(id: string, model?: string): Promise<Entry> {
  const res = await api.post<ApiResponse<Entry>>(`/analyze/entry/${id}`, { model })
  return res.data.data
}

// 批量分析条目
export async function analyzeBatch(entryIds: string[]): Promise<{ processed: string[]; skipped: string[] }> {
  const res = await api.post<ApiResponse<{ processed: string[]; skipped: string[] }>>('/analyze/batch', { entryIds })
  return res.data.data
}
