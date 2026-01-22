export interface Entry {
  id: string
  title: string
  url: string
  description: string | null
  language: string | null
  stars: number | null
  tags: string[]
  source: string
  published_at: string | null
  collected_at: string
  priority: number
}

export interface StatsSummary {
  total_count: number
  by_priority: Record<string, number>
  by_source: Record<string, number>
}

export interface ApiResponse<T> {
  data: T
  meta: Record<string, unknown>
  error: { code: string; message: string } | null
}
