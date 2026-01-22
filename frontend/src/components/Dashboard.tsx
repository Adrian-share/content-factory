import { useQuery } from '@tanstack/react-query'
import { fetchStats } from '../api/client'
import { StatsCard } from './StatsCard'

export function Dashboard() {
  const { data: stats } = useQuery({ queryKey: ['stats'], queryFn: fetchStats })

  if (!stats) return <div>Loading...</div>

  return (
    <div className="grid grid-cols-4 gap-4 mb-6">
      <StatsCard label="总数" value={stats.total_count} />
      <StatsCard label="值得看" value={stats.by_priority['2'] || 0} color="bg-blue-100" />
      <StatsCard label="已收藏" value={stats.by_priority['3'] || 0} color="bg-yellow-100" />
      <StatsCard label="未标记" value={stats.by_priority['0'] || 0} color="bg-gray-100" />
    </div>
  )
}
