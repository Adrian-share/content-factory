import { useQuery } from '@tanstack/react-query'
import { fetchEntries } from '../api/client'
import { EntryCard } from './EntryCard'
import type { Entry } from '../api/types'

interface Props {
  filters?: { date?: string; source?: string; priority?: number }
  aiScoreFilter?: string
  aiCategoryFilter?: string
}

export function EntryList({ filters, aiScoreFilter, aiCategoryFilter }: Props) {
  const { data: entries, isLoading } = useQuery({
    queryKey: ['entries', filters, aiScoreFilter, aiCategoryFilter],
    queryFn: () => fetchEntries(filters),
  })

  if (isLoading) return <div>Loading...</div>
  if (!entries?.length) return <div className="text-gray-500">暂无数据</div>

  // 应用 AI 筛选
  const filteredEntries = entries.filter(entry => {
    // AI 评分筛选
    if (aiScoreFilter) {
      const scoreThreshold = parseInt(aiScoreFilter)
      if (!entry.ai_score || entry.ai_score < scoreThreshold) {
        return false
      }
    }

    // AI 分类筛选
    if (aiCategoryFilter) {
      if (entry.ai_category !== aiCategoryFilter) {
        return false
      }
    }

    return true
  })

  if (!filteredEntries.length) return <div className="text-gray-500">暂无符合条件的数据</div>

  return (
    <div>
      {filteredEntries.map((entry) => (
        <EntryCard key={entry.id} entry={entry} />
      ))}
    </div>
  )
}
