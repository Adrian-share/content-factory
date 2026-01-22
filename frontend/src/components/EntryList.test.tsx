import { describe, it, expect, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import { EntryList } from './EntryList'
import { useQuery, QueryClient, QueryClientProvider } from '@tanstack/react-query'
import type { Entry } from '../api/types'

// Mock the useQuery hook
vi.mock('@tanstack/react-query', async (importOriginal) => {
  const actual = await importOriginal()
  return {
    ...actual,
    useQuery: vi.fn()
  }
})

const queryClient = new QueryClient()

const renderWithProvider = (ui: React.ReactElement) => {
  return render(<QueryClientProvider client={queryClient}>{ui}</QueryClientProvider>)
}

const mockEntries: Entry[] = [
  {
    id: '1',
    title: 'Test Project 1',
    url: 'https://github.com/test/project1',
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
  },
  {
    id: '2',
    title: 'Test Project 2',
    url: 'https://github.com/test/project2',
    description: 'Another test project',
    language: 'JavaScript',
    stars: 50,
    tags: ['test', 'frontend'],
    source: 'GitHub',
    published_at: '2024-01-01',
    collected_at: '2024-01-01',
    priority: 0,
    hash: 'def456',
    ai_summary: 'This is another test project focused on frontend development.',
    ai_tags: ['test', 'frontend', 'react'],
    ai_score: 75,
    ai_category: '前端开发',
    ai_analysis: 'Detailed analysis of the second test project...',
    ai_processed_at: '2024-01-01',
    ai_model_used: 'doubao-light',
    ai_cost: 0.005
  }
]

describe('EntryList', () => {
  it('renders loading state when data is fetching', () => {
    ;(useQuery as vi.Mock).mockReturnValue({
      data: undefined,
      isLoading: true,
      error: null
    })

    renderWithProvider(<EntryList filters={{}} />)

    expect(screen.getByText(/Loading.../)).toBeInTheDocument()
  })

  it('renders empty state when no entries', () => {
    ;(useQuery as vi.Mock).mockReturnValue({
      data: [],
      isLoading: false,
      error: null
    })

    renderWithProvider(<EntryList filters={{}} />)

    expect(screen.getByText(/暂无数据/)).toBeInTheDocument()
  })

  it('renders entries when data is available', () => {
    ;(useQuery as vi.Mock).mockReturnValue({
      data: mockEntries,
      isLoading: false,
      error: null
    })

    renderWithProvider(<EntryList filters={{}} />)

    expect(screen.getByText('Test Project 1')).toBeInTheDocument()
    expect(screen.getByText('Test Project 2')).toBeInTheDocument()
  })

  it('applies AI score filter correctly', () => {
    ;(useQuery as vi.Mock).mockReturnValue({
      data: mockEntries,
      isLoading: false,
      error: null
    })

    renderWithProvider(<EntryList filters={{}} aiScoreFilter="80" />)

    expect(screen.getByText('Test Project 1')).toBeInTheDocument()
    expect(screen.queryByText('Test Project 2')).not.toBeInTheDocument()
  })

  it('applies AI category filter correctly', () => {
    ;(useQuery as vi.Mock).mockReturnValue({
      data: mockEntries,
      isLoading: false,
      error: null
    })

    renderWithProvider(<EntryList filters={{}} aiCategoryFilter="人工智能" />)

    expect(screen.getByText('Test Project 1')).toBeInTheDocument()
    expect(screen.queryByText('Test Project 2')).not.toBeInTheDocument()
  })
})
