import { useState } from 'react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { Dashboard } from './components/Dashboard'
import { EntryList } from './components/EntryList'
import { FilterBar } from './components/FilterBar'
import { triggerCollect } from './api/client'

function App() {
  const [priorityFilter, setPriorityFilter] = useState<number | undefined>()
  const [aiScoreFilter, setAiScoreFilter] = useState<string>('')
  const [aiCategoryFilter, setAiCategoryFilter] = useState<string>('')
  const queryClient = useQueryClient()

  const collectMutation = useMutation({
    mutationFn: triggerCollect,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['entries'] })
      queryClient.invalidateQueries({ queryKey: ['stats'] })
    },
  })

  return (
    <div className="max-w-4xl mx-auto p-6">
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-2xl font-bold">Content Factory</h1>
        <button
          onClick={() => collectMutation.mutate()}
          disabled={collectMutation.isPending}
          className="bg-blue-500 text-white px-4 py-2 rounded hover:bg-blue-600 disabled:opacity-50"
        >
          {collectMutation.isPending ? '采集中...' : '手动采集'}
        </button>
      </div>

      <Dashboard />

      <div className="flex gap-2 mb-4">
        {[undefined, 0, 1, 2, 3].map((p) => (
          <button
            key={p ?? 'all'}
            onClick={() => setPriorityFilter(p)}
            className={`px-3 py-1 rounded ${
              priorityFilter === p ? 'bg-blue-500 text-white' : 'bg-gray-100'
            }`}
          >
            {p === undefined ? '全部' : p === 0 ? '未标记' : p === 1 ? '无用' : p === 2 ? '值得看' : '收藏'}
          </button>
        ))}
      </div>

      <FilterBar
        aiScoreFilter={aiScoreFilter}
        aiCategoryFilter={aiCategoryFilter}
        onScoreFilterChange={setAiScoreFilter}
        onCategoryFilterChange={setAiCategoryFilter}
      />

      <EntryList
        filters={{ priority: priorityFilter }}
        aiScoreFilter={aiScoreFilter}
        aiCategoryFilter={aiCategoryFilter}
      />
    </div>
  )
}

export default App
