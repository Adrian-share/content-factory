import { useMutation, useQueryClient } from '@tanstack/react-query'
import type { Entry } from '../api/types'
import { updatePriority } from '../api/client'

interface Props {
  entry: Entry
}

const priorityColors = ['bg-gray-200', 'bg-red-200', 'bg-blue-200', 'bg-yellow-200']

export function EntryCard({ entry }: Props) {
  const queryClient = useQueryClient()
  const mutation = useMutation({
    mutationFn: (p: number) => updatePriority(entry.id, p),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['entries'] })
      queryClient.invalidateQueries({ queryKey: ['stats'] })
    },
  })

  return (
    <div className="border rounded-lg p-4 mb-3">
      <div className="flex justify-between items-start">
        <a
          href={entry.url}
          target="_blank"
          rel="noopener noreferrer"
          className="text-lg font-medium text-blue-600 hover:underline"
        >
          {entry.title}
        </a>
        <div className="flex gap-1">
          {[1, 2, 3].map((p) => (
            <button
              key={p}
              onClick={() => mutation.mutate(p)}
              className={`px-2 py-1 text-xs rounded ${
                entry.priority === p ? priorityColors[p] : 'bg-gray-100 hover:bg-gray-200'
              }`}
            >
              {p}
            </button>
          ))}
        </div>
      </div>
      {entry.description && (
        <p className="text-sm text-gray-600 mt-2 line-clamp-2">{entry.description}</p>
      )}
      <div className="flex gap-2 mt-2 text-xs text-gray-500">
        {entry.tags.map((tag) => (
          <span key={tag} className="bg-gray-100 px-2 py-0.5 rounded">{tag}</span>
        ))}
        {entry.stars && <span>⭐ {entry.stars}</span>}
      </div>
    </div>
  )
}
