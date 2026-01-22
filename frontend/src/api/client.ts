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
