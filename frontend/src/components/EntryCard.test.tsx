import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import { EntryCard } from './EntryCard'
import type { Entry } from '../api/types'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'

const queryClient = new QueryClient()

const renderWithProvider = (ui: React.ReactElement) => {
  return render(<QueryClientProvider client={queryClient}>{ui}</QueryClientProvider>)
}

const mockEntry: Entry = {
  id: '1',
  title: 'Test Project',
  url: 'https://github.com/test/project',
  description: 'A test project for demonstration',
  language: 'Python',
  stars: 100,
  tags: ['test', 'demo'],
  source: 'GitHub',
  published_at: '2024-01-01',
  collected_at: '2024-01-01',
  priority: 0,
  hash: 'abc123',
  ai_summary: 'This is a test project that demonstrates how to use AI analysis.',
  ai_tags: ['test', 'demo', 'ai'],
  ai_score: 85,
  ai_category: '人工智能',
  ai_analysis: 'Detailed analysis of the test project...',
  ai_processed_at: '2024-01-01',
  ai_model_used: 'doubao-pro',
  ai_cost: 0.01
}

describe('EntryCard', () => {
  it('renders basic entry information', () => {
    const entryWithoutAI = { ...mockEntry, ai_summary: undefined, ai_tags: undefined, ai_score: undefined, ai_category: undefined }
    renderWithProvider(<EntryCard entry={entryWithoutAI} />)

    expect(screen.getByText(entryWithoutAI.title)).toBeInTheDocument()
    expect(screen.getByText(entryWithoutAI.description!)).toBeInTheDocument()
    expect(screen.getByText(/100/)).toBeInTheDocument()
  })

  it('renders AI analysis information when available', () => {
    renderWithProvider(<EntryCard entry={mockEntry} />)

    expect(screen.getByText(mockEntry.ai_summary!)).toBeInTheDocument()
    expect(screen.getByText(/AI 评分: 85分/)).toBeInTheDocument()
    expect(screen.getByText('分类: 人工智能')).toBeInTheDocument()
    expect(screen.getByText('test')).toBeInTheDocument()
    expect(screen.getByText('demo')).toBeInTheDocument()
    expect(screen.getByText('ai')).toBeInTheDocument()
  })

  it('renders priority badge correctly', () => {
    const highPriorityEntry = { ...mockEntry, priority: 3 }
    renderWithProvider(<EntryCard entry={highPriorityEntry} />)

    expect(screen.getByText('3')).toBeInTheDocument()
  })

  it('renders language badge correctly', () => {
    const entryWithLanguage = { ...mockEntry, ai_summary: undefined, ai_tags: undefined, ai_score: undefined, ai_category: undefined }
    renderWithProvider(<EntryCard entry={entryWithLanguage} />)

    expect(screen.getByText(entryWithLanguage.language!)).toBeInTheDocument()
  })
})
