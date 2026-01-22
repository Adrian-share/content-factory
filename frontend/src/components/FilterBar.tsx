import React from 'react'

interface FilterBarProps {
  aiScoreFilter: string
  aiCategoryFilter: string
  onScoreFilterChange: (score: string) => void
  onCategoryFilterChange: (category: string) => void
}

export const FilterBar: React.FC<FilterBarProps> = ({
  aiScoreFilter,
  aiCategoryFilter,
  onScoreFilterChange,
  onCategoryFilterChange
}) => {
  const categories = [
    '', '前端开发', '后端开发', '人工智能', '数据科学', '网络安全', '区块链'
  ]

  return (
    <div className="bg-white rounded-lg shadow-sm p-4 mb-6">
      <div className="flex flex-wrap gap-4 items-center">
        <div>
          <label htmlFor="ai-score-filter" className="block text-sm font-medium text-gray-700 mb-2">
            AI 评分
          </label>
          <select
            id="ai-score-filter"
            value={aiScoreFilter}
            onChange={(e) => onScoreFilterChange(e.target.value)}
            className="p-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
          >
            <option value="">所有评分</option>
            <option value="80+">80分以上</option>
            <option value="70+">70分以上</option>
            <option value="60+">60分以上</option>
          </select>
        </div>

        <div>
          <label htmlFor="ai-category-filter" className="block text-sm font-medium text-gray-700 mb-2">
            分类
          </label>
          <select
            id="ai-category-filter"
            value={aiCategoryFilter}
            onChange={(e) => onCategoryFilterChange(e.target.value)}
            className="p-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
          >
            {categories.map(category => (
              <option key={category} value={category}>
                {category || '所有分类'}
              </option>
            ))}
          </select>
        </div>
      </div>
    </div>
  )
}
