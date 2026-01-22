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

      {/* AI 摘要 */}
      {entry.ai_summary && (
        <p className="text-sm text-green-600 mt-2 line-clamp-2">
          <strong>AI 摘要:</strong> {entry.ai_summary}
        </p>
      )}

      {/* 原始描述 */}
      {entry.description && !entry.ai_summary && (
        <p className="text-sm text-gray-600 mt-2 line-clamp-2">{entry.description}</p>
      )}

      {/* 标签 */}
      <div className="flex gap-2 mt-2 text-xs text-gray-500 flex-wrap">
        {entry.language && <span className="bg-green-100 px-2 py-0.5 rounded text-green-700">{entry.language}</span>}
        {entry.tags.map((tag) => (
          <span key={tag} className="bg-gray-100 px-2 py-0.5 rounded">{tag}</span>
        ))}
        {entry.ai_tags && entry.ai_tags.length > 0 && (
          <>
            {entry.ai_tags.filter(tag => !entry.tags.includes(tag)).map((tag) => (
              <span key={`ai-${tag}`} className="bg-blue-100 px-2 py-0.5 rounded text-blue-700">{tag}</span>
            ))}
          </>
        )}
        {entry.stars && <span>⭐ {entry.stars}</span>}
      </div>

      {/* AI 评分和分类 */}
      <div className="flex gap-2 mt-2 text-xs">
        {entry.ai_score && (
          <span className="bg-yellow-100 px-2 py-0.5 rounded text-yellow-700">
            AI 评分: {entry.ai_score}分
          </span>
        )}
        {entry.ai_category && (
          <span className="bg-purple-100 px-2 py-0.5 rounded text-purple-700">
            分类: {entry.ai_category}
          </span>
        )}
      </div>
    </div>
  )
}
