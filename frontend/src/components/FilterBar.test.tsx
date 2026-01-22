import { describe, it, expect } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import { FilterBar } from './FilterBar'

describe('FilterBar', () => {
  it('renders AI score and category filters', () => {
    render(
      <FilterBar
        aiScoreFilter=""
        aiCategoryFilter=""
        onScoreFilterChange={() => {}}
        onCategoryFilterChange={() => {}}
      />
    )

    expect(screen.getByLabelText(/AI 评分/)).toBeInTheDocument()
    expect(screen.getByLabelText(/分类/)).toBeInTheDocument()
  })

  it('calls onScoreFilterChange when score filter is changed', () => {
    const handleScoreChange = (value: string) => {
      scoreValue = value
    }
    let scoreValue = ''

    render(
      <FilterBar
        aiScoreFilter=""
        aiCategoryFilter=""
        onScoreFilterChange={handleScoreChange}
        onCategoryFilterChange={() => {}}
      />
    )

    fireEvent.change(screen.getByLabelText(/AI 评分/), { target: { value: '80+' } })
    expect(scoreValue).toBe('80+')
  })

  it('calls onCategoryFilterChange when category filter is changed', () => {
    const handleCategoryChange = (value: string) => {
      categoryValue = value
    }
    let categoryValue = ''

    render(
      <FilterBar
        aiScoreFilter=""
        aiCategoryFilter=""
        onScoreFilterChange={() => {}}
        onCategoryFilterChange={handleCategoryChange}
      />
    )

    fireEvent.change(screen.getByLabelText(/分类/), { target: { value: '人工智能' } })
    expect(categoryValue).toBe('人工智能')
  })
})
