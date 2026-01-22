import { useQuery } from '@tanstack/react-query'
import { fetchEntries } from '../api/client'
import { EntryCard } from './EntryCard'

interface Props {
  filters?: { date?: string; source?: string; priority?: number }
}

export function EntryList({ filters }: Props) {
  const { data: entries, isLoading } = useQuery({
    queryKey: ['entries', filters],
    queryFn: () => fetchEntries(filters),
  })

  if (isLoading) return <div>Loading...</div>
  if (!entries?.length) return <div className="text-gray-500">暂无数据</div>

  return (
    <div>
      {entries.map((entry) => (
        <EntryCard key={entry.id} entry={entry} />
      ))}
    </div>
  )
}
