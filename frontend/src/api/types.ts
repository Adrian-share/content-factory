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

  // AI 分析字段
  ai_summary: string | null
  ai_tags: string[]
  ai_score: number | null
  ai_category: string | null
  ai_analysis: string | null
  ai_processed_at: string | null
  ai_model_used: string | null
  ai_cost: number | null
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
