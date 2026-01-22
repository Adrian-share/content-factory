# Content Factory RSS Collector MVP 实现计划

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

## 1. Goal（目标）

构建本地 RSS 内容聚合工具，支持 GitHub Trending 采集、API 查询、前端展示和优先级标记。

**核心交付物：**
- 可定时运行的 RSS 采集器
- 本地 REST API 服务
- 可视化 Dashboard 前端

---

## 2. Non-Goals（非目标）

MVP 阶段明确不做：
- ❌ 用户认证/多用户支持
- ❌ 云端部署/远程访问
- ❌ AI 内容摘要/分析
- ❌ 除 GitHub Trending RSS 外的其他数据源
- ❌ 移动端适配
- ❌ 数据导出功能（CSV/Excel）
- ❌ 全文搜索
- ❌ 单元测试（MVP 后补充）

---

## 3. 技术边界

| 层级 | 技术选型 | 边界说明 |
|------|----------|----------|
| 采集层 | Python 3.11 + feedparser | 只处理标准 RSS/Atom，不做 HTML 爬虫 |
| 存储层 | SQLite + JSONL | 单文件数据库，不用 PostgreSQL/MySQL |
| API 层 | FastAPI + Uvicorn | 本地 8800 端口，无鉴权 |
| 前端 | Vite + React + TypeScript | SPA，不做 SSR，不用 Next.js |
| 样式 | Tailwind CSS | 不引入 UI 组件库（Ant Design/MUI） |
| 定时 | macOS launchd | 不用 cron/celery/APScheduler |

---

## 4. 执行顺序

```
Task 1-2: 后端采集层（SQLite 写入 + Pipeline）
    ↓
Task 3: API 层（FastAPI 端点）
    ↓
Task 4-8: 前端（初始化 → API 客户端 → 组件 → 整合）
    ↓
Task 9-10: 运维（定时任务 + 启动脚本）
```

---

## 5. Done 判定标准

**MVP 完成的定义：**

| 验收项 | 判定标准 |
|--------|----------|
| 采集器 | `python -m app collect` 成功执行，`data/content.db` 有数据，`data/YYYY-MM-DD/*.jsonl` 文件生成 |
| API | `curl localhost:8800/api/entries` 返回 JSON 数据，`/api/stats/summary` 返回统计 |
| 前端 | 浏览器打开 `localhost:5173`，显示 Dashboard 统计卡片 + 条目列表 |
| 优先级 | 点击 [1][2][3] 按钮后，刷新页面优先级保持不变 |
| 手动采集 | 前端点击"手动采集"按钮，列表更新 |
| 定时任务 | `launchctl list | grep contentfactory` 显示任务已加载 |

**端到端验收流程：**
1. 启动 API：`uvicorn app.api.main:app --port 8800`
2. 启动前端：`cd frontend && npm run dev`
3. 打开 http://localhost:5173
4. 点击"手动采集" → 等待完成 → 列表显示条目
5. 对任意条目点击优先级按钮 → 刷新页面 → 优先级保持
6. Dashboard 统计数字与列表条目数一致

---

## 6. 任务拆解（10 Tasks）

| Task | 名称 | 产出 |
|------|------|------|
| 1 | 完善采集器 | SQLite 写入功能 |
| 2 | Pipeline 模块 | 统一 CLI 入口 |
| 3 | FastAPI 应用 | REST API 端点 |
| 4 | React 初始化 | Vite + Tailwind 项目 |
| 5 | API 客户端 | TypeScript 类型 + axios |
| 6 | Dashboard 组件 | 统计卡片 |
| 7 | EntryList 组件 | 条目列表 + 优先级按钮 |
| 8 | 主页面整合 | App.tsx 完整页面 |
| 9 | launchd 配置 | 定时采集任务 |
| 10 | 启动脚本 | requirements.txt + start.sh |

---

## Task 1: 完善采集器 — 集成 SQLite 写入

**Files:**
- Modify: `app/collectors/github_trending.py`
- Modify: `app/database.py`

**Step 1: 修改 database.py 添加 upsert 函数**

```python
# app/database.py 末尾添加
import json
from sqlmodel import select

def upsert_entry(session: Session, data: dict) -> Entry:
    """插入或更新条目，保留 priority。"""
    existing = session.get(Entry, data["id"])
    if existing:
        for k, v in data.items():
            if k != "priority":  # 保留用户设置的优先级
                setattr(existing, k, json.dumps(v) if k == "tags" else v)
        session.add(existing)
        return existing
    entry = Entry(
        id=data["id"],
        title=data["title"],
        url=data["url"],
        description=data.get("description"),
        language=data.get("language"),
        stars=data.get("stars"),
        tags=json.dumps(data.get("tags", [])),
        source=data["source"],
        published_at=data.get("published_at"),
        collected_at=data["collected_at"],
        hash=data.get("hash"),
    )
    session.add(entry)
    return entry
```

**Step 2: 修改 github_trending.py 添加 SQLite 写入**

在 `main()` 函数中，采集后同时写入 SQLite：

```python
# 在 main() 函数的 for 循环内，write_records 之后添加：
from app.database import init_db, get_session, upsert_entry

# main() 开头添加
init_db()

# for 循环内添加
with get_session() as session:
    for record in records:
        upsert_entry(session, record)
    session.commit()
```

**Step 3: 测试采集器**

Run: `cd "/Users/adrian/Documents/dev/content factory/content source" && python -m app.collectors.github_trending --feeds-config config/feeds.yaml`

Expected: 输出 JSONL 文件 + SQLite 数据库 `data/content.db`

**Step 4: Commit**

```bash
git add app/database.py app/collectors/github_trending.py
git commit -m "feat: collector writes to SQLite + JSONL"
```

---

## Task 2: 创建 Pipeline 模块 — 统一采集入口

**Files:**
- Create: `app/pipeline.py`

**Step 1: 创建 pipeline.py**

```python
"""采集流程编排。"""
import datetime as dt
import json
from pathlib import Path
from app.database import init_db, get_session, upsert_entry
from app.models import Run
from app.collectors.github_trending import load_feeds, collect_feed, write_records

def run_collection(
    config_path: Path = Path("config/feeds.yaml"),
    output_base: Path = Path("data"),
    feed_id: str | None = None,
) -> Run:
    """执行一次完整采集。"""
    init_db()

    now = dt.datetime.now(dt.timezone.utc)
    run_id = f"run_{now.strftime('%Y%m%d_%H%M%S')}"
    date_str = now.strftime("%Y-%m-%d")
    output_dir = output_base / date_str

    run = Run(
        run_id=run_id,
        date=date_str,
        status="running",
        start_at=now.isoformat(),
    )

    feeds = load_feeds(config_path)
    if feed_id:
        feeds = [f for f in feeds if f["id"] == feed_id]

    total_entries = 0
    errors = 0

    with get_session() as session:
        for feed in feeds:
            try:
                records = collect_feed(feed, collected_at=now.isoformat())
                write_records(records, output_dir=output_dir, feed_id=feed["id"])
                for record in records:
                    upsert_entry(session, record)
                total_entries += len(records)
            except Exception as e:
                errors += 1
                print(f"Error collecting {feed['id']}: {e}")

        run.end_at = dt.datetime.now(dt.timezone.utc).isoformat()
        run.entries_count = total_entries
        run.errors_count = errors
        run.status = "success" if errors == 0 else ("degraded" if total_entries > 0 else "failed")
        session.add(run)
        session.commit()

    return run
```

**Step 2: 创建 CLI 入口 `app/__main__.py`**

```python
"""CLI 入口。"""
import argparse
from pathlib import Path
from app.pipeline import run_collection

def main():
    parser = argparse.ArgumentParser(description="Content Factory CLI")
    parser.add_argument("command", choices=["collect"], help="命令")
    parser.add_argument("--feed-id", help="指定 feed ID")
    args = parser.parse_args()

    if args.command == "collect":
        run = run_collection(feed_id=args.feed_id)
        print(f"Run {run.run_id}: {run.status} ({run.entries_count} entries, {run.errors_count} errors)")

if __name__ == "__main__":
    main()
```

**Step 3: 测试 Pipeline**

Run: `cd "/Users/adrian/Documents/dev/content factory/content source" && python -m app collect`

Expected: 输出运行结果，生成 `data/YYYY-MM-DD/` 目录和 SQLite 记录

**Step 4: Commit**

```bash
git add app/pipeline.py app/__main__.py
git commit -m "feat: add pipeline module with unified CLI"
```

---

## Task 3: 创建 FastAPI 应用 — 基础结构

**Files:**
- Create: `app/api/__init__.py`
- Create: `app/api/main.py`
- Create: `app/api/schemas.py`

**Step 1: 创建 schemas.py**

```python
"""API 响应模型。"""
from typing import Any, Generic, TypeVar, Optional
from pydantic import BaseModel

T = TypeVar("T")

class ApiResponse(BaseModel, Generic[T]):
    data: T
    meta: dict = {}
    error: Optional[dict] = None

class EntryOut(BaseModel):
    id: str
    title: str
    url: str
    description: Optional[str]
    language: Optional[str]
    stars: Optional[int]
    tags: list[str]
    source: str
    published_at: Optional[str]
    collected_at: str
    priority: int

class PriorityUpdate(BaseModel):
    priority: int

class StatsSummary(BaseModel):
    total_count: int
    by_priority: dict[str, int]
    by_source: dict[str, int]
```

**Step 2: 创建 main.py**

```python
"""FastAPI 应用入口。"""
import json
from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import select, func
from app.database import init_db, get_session
from app.models import Entry, Run, FeedConfig
from app.api.schemas import ApiResponse, EntryOut, PriorityUpdate, StatsSummary

app = FastAPI(title="Content Factory API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup():
    init_db()

@app.get("/api/entries", response_model=ApiResponse[list[EntryOut]])
def list_entries(
    date: str | None = None,
    source: str | None = None,
    priority: int | None = None,
    limit: int = Query(default=100, le=500),
    offset: int = 0,
):
    with get_session() as session:
        stmt = select(Entry)
        if date:
            stmt = stmt.where(Entry.collected_at.startswith(date))
        if source:
            stmt = stmt.where(Entry.source == source)
        if priority is not None:
            stmt = stmt.where(Entry.priority == priority)
        stmt = stmt.order_by(Entry.collected_at.desc()).offset(offset).limit(limit)
        entries = session.exec(stmt).all()
        result = [
            EntryOut(**{**e.model_dump(), "tags": json.loads(e.tags)})
            for e in entries
        ]
        return ApiResponse(data=result, meta={"count": len(result)})

@app.get("/api/entries/{entry_id}", response_model=ApiResponse[EntryOut])
def get_entry(entry_id: str):
    with get_session() as session:
        entry = session.get(Entry, entry_id)
        if not entry:
            raise HTTPException(404, "Entry not found")
        return ApiResponse(
            data=EntryOut(**{**entry.model_dump(), "tags": json.loads(entry.tags)})
        )

@app.patch("/api/entries/{entry_id}/priority", response_model=ApiResponse[EntryOut])
def update_priority(entry_id: str, body: PriorityUpdate):
    with get_session() as session:
        entry = session.get(Entry, entry_id)
        if not entry:
            raise HTTPException(404, "Entry not found")
        entry.priority = body.priority
        session.add(entry)
        session.commit()
        session.refresh(entry)
        return ApiResponse(
            data=EntryOut(**{**entry.model_dump(), "tags": json.loads(entry.tags)})
        )

@app.get("/api/stats/summary", response_model=ApiResponse[StatsSummary])
def get_stats():
    with get_session() as session:
        total = session.exec(select(func.count(Entry.id))).one()

        priority_counts = session.exec(
            select(Entry.priority, func.count(Entry.id)).group_by(Entry.priority)
        ).all()
        by_priority = {str(p): c for p, c in priority_counts}

        source_counts = session.exec(
            select(Entry.source, func.count(Entry.id)).group_by(Entry.source)
        ).all()
        by_source = {s: c for s, c in source_counts}

        return ApiResponse(
            data=StatsSummary(
                total_count=total,
                by_priority=by_priority,
                by_source=by_source,
            )
        )

@app.post("/api/collect", response_model=ApiResponse[dict])
def trigger_collect(feed_id: str | None = None):
    from app.pipeline import run_collection
    run = run_collection(feed_id=feed_id)
    return ApiResponse(
        data={"run_id": run.run_id, "status": run.status, "entries_count": run.entries_count}
    )
```

**Step 3: 创建 `__init__.py`**

```python
# app/api/__init__.py
```

**Step 4: 测试 API**

Run: `cd "/Users/adrian/Documents/dev/content factory/content source" && uvicorn app.api.main:app --port 8800 --reload`

Test: `curl http://localhost:8800/api/stats/summary`

Expected: JSON 响应 `{"data": {...}, "meta": {}, "error": null}`

**Step 5: Commit**

```bash
git add app/api/
git commit -m "feat: add FastAPI with entries, stats, collect endpoints"
```

---

## Task 4: 创建 React 前端 — 项目初始化

**Files:**
- Create: `frontend/` 目录结构

**Step 1: 初始化 Vite + React + TypeScript**

```bash
cd "/Users/adrian/Documents/dev/content factory/content source"
npm create vite@latest frontend -- --template react-ts
cd frontend
npm install
npm install @tanstack/react-query axios tailwindcss postcss autoprefixer
npx tailwindcss init -p
```

**Step 2: 配置 Tailwind**

修改 `frontend/tailwind.config.js`:
```javascript
/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: { extend: {} },
  plugins: [],
}
```

修改 `frontend/src/index.css`:
```css
@tailwind base;
@tailwind components;
@tailwind utilities;
```

**Step 3: 配置 Vite 代理**

修改 `frontend/vite.config.ts`:
```typescript
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/api': 'http://localhost:8800'
    }
  }
})
```

**Step 4: 测试前端启动**

Run: `cd "/Users/adrian/Documents/dev/content factory/content source/frontend" && npm run dev`

Expected: 浏览器打开 http://localhost:5173 显示 Vite 默认页面

**Step 5: Commit**

```bash
git add frontend/
git commit -m "feat: init React frontend with Vite + Tailwind"
```

---

## Task 5: 创建前端 — API 层和类型定义

**Files:**
- Create: `frontend/src/api/client.ts`
- Create: `frontend/src/api/types.ts`

**Step 1: 创建类型定义**

```typescript
// frontend/src/api/types.ts
export interface Entry {
  id: string
  title: string
  url: string
  description: string | null
  language: string | null
  stars: number | null
  tags: string[]
  source: string
  published_at: string | null
  collected_at: string
  priority: number
}

export interface StatsSummary {
  total_count: number
  by_priority: Record<string, number>
  by_source: Record<string, number>
}

export interface ApiResponse<T> {
  data: T
  meta: Record<string, unknown>
  error: { code: string; message: string } | null
}
```

**Step 2: 创建 API 客户端**

```typescript
// frontend/src/api/client.ts
import axios from 'axios'
import type { Entry, StatsSummary, ApiResponse } from './types'

const api = axios.create({ baseURL: '/api' })

export async function fetchEntries(params?: {
  date?: string
  source?: string
  priority?: number
}): Promise<Entry[]> {
  const res = await api.get<ApiResponse<Entry[]>>('/entries', { params })
  return res.data.data
}

export async function updatePriority(id: string, priority: number): Promise<Entry> {
  const res = await api.patch<ApiResponse<Entry>>(`/entries/${id}/priority`, { priority })
  return res.data.data
}

export async function fetchStats(): Promise<StatsSummary> {
  const res = await api.get<ApiResponse<StatsSummary>>('/stats/summary')
  return res.data.data
}

export async function triggerCollect(): Promise<{ run_id: string; status: string }> {
  const res = await api.post<ApiResponse<{ run_id: string; status: string }>>('/collect')
  return res.data.data
}
```

**Step 3: Commit**

```bash
git add frontend/src/api/
git commit -m "feat: add API client and types"
```

---

## Task 6: 创建前端 — Dashboard 组件

**Files:**
- Create: `frontend/src/components/StatsCard.tsx`
- Create: `frontend/src/components/Dashboard.tsx`

**Step 1: 创建 StatsCard**

```typescript
// frontend/src/components/StatsCard.tsx
interface Props {
  label: string
  value: number
  color?: string
}

export function StatsCard({ label, value, color = 'bg-gray-100' }: Props) {
  return (
    <div className={`${color} rounded-lg p-4 text-center`}>
      <div className="text-2xl font-bold">{value}</div>
      <div className="text-sm text-gray-600">{label}</div>
    </div>
  )
}
```

**Step 2: 创建 Dashboard**

```typescript
// frontend/src/components/Dashboard.tsx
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
```

**Step 3: Commit**

```bash
git add frontend/src/components/
git commit -m "feat: add Dashboard and StatsCard components"
```

---

## Task 7: 创建前端 — EntryList 组件

**Files:**
- Create: `frontend/src/components/EntryCard.tsx`
- Create: `frontend/src/components/EntryList.tsx`

**Step 1: 创建 EntryCard**

```typescript
// frontend/src/components/EntryCard.tsx
import { useMutation, useQueryClient } from '@tanstack/react-query'
import type { Entry } from '../api/types'
import { updatePriority } from '../api/client'

interface Props {
  entry: Entry
}

const priorityLabels = ['', '无用', '值得看', '收藏']
const priorityColors = ['bg-gray-200', 'bg-red-200', 'bg-blue-200', 'bg-yellow-200']

export function EntryCard({ entry }: Props) {
  const queryClient = useQueryClient()
  const mutation = useMutation({
    mutationFn: (p: number) => updatePriority(entry.id, p),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['entries'] }),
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
```

**Step 2: 创建 EntryList**

```typescript
// frontend/src/components/EntryList.tsx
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
```

**Step 3: Commit**

```bash
git add frontend/src/components/
git commit -m "feat: add EntryCard and EntryList components"
```

---

## Task 8: 创建前端 — 主页面整合

**Files:**
- Modify: `frontend/src/App.tsx`
- Modify: `frontend/src/main.tsx`

**Step 1: 修改 main.tsx 添加 QueryClient**

```typescript
// frontend/src/main.tsx
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import './index.css'
import App from './App'

const queryClient = new QueryClient()

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <QueryClientProvider client={queryClient}>
      <App />
    </QueryClientProvider>
  </StrictMode>,
)
```

**Step 2: 修改 App.tsx**

```typescript
// frontend/src/App.tsx
import { useState } from 'react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { Dashboard } from './components/Dashboard'
import { EntryList } from './components/EntryList'
import { triggerCollect } from './api/client'

function App() {
  const [priorityFilter, setPriorityFilter] = useState<number | undefined>()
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

      <EntryList filters={{ priority: priorityFilter }} />
    </div>
  )
}

export default App
```

**Step 3: 测试完整流程**

Terminal 1: `cd "/Users/adrian/Documents/dev/content factory/content source" && uvicorn app.api.main:app --port 8800 --reload`

Terminal 2: `cd "/Users/adrian/Documents/dev/content factory/content source/frontend" && npm run dev`

Test: 打开 http://localhost:5173，点击"手动采集"，查看数据展示

**Step 4: Commit**

```bash
git add frontend/src/
git commit -m "feat: integrate Dashboard and EntryList in App"
```

---

## Task 9: 配置 launchd 定时任务

**Files:**
- Create: `scripts/collect.sh`
- Create: `~/Library/LaunchAgents/com.contentfactory.collect.plist`

**Step 1: 创建采集脚本**

```bash
#!/bin/bash
# scripts/collect.sh
cd "/Users/adrian/Documents/dev/content factory/content source"
source .venv/bin/activate 2>/dev/null || true
python -m app collect >> data/collect.log 2>&1
```

**Step 2: 创建 launchd plist**

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.contentfactory.collect</string>
    <key>ProgramArguments</key>
    <array>
        <string>/bin/bash</string>
        <string>/Users/adrian/Documents/dev/content factory/content source/scripts/collect.sh</string>
    </array>
    <key>StartCalendarInterval</key>
    <dict>
        <key>Hour</key>
        <integer>9</integer>
        <key>Minute</key>
        <integer>0</integer>
    </dict>
    <key>StandardOutPath</key>
    <string>/Users/adrian/Documents/dev/content factory/content source/data/launchd.log</string>
    <key>StandardErrorPath</key>
    <string>/Users/adrian/Documents/dev/content factory/content source/data/launchd.log</string>
</dict>
</plist>
```

**Step 3: 安装定时任务**

```bash
chmod +x "/Users/adrian/Documents/dev/content factory/content source/scripts/collect.sh"
cp com.contentfactory.collect.plist ~/Library/LaunchAgents/
launchctl load ~/Library/LaunchAgents/com.contentfactory.collect.plist
```

**Step 4: 验证**

Run: `launchctl list | grep contentfactory`

Expected: 显示 `com.contentfactory.collect`

**Step 5: Commit**

```bash
git add scripts/
git commit -m "feat: add launchd scheduled collection"
```

---

## Task 10: 创建 requirements.txt 和启动脚本

**Files:**
- Create: `requirements.txt`
- Create: `scripts/start.sh`

**Step 1: 创建 requirements.txt**

```
fastapi>=0.109.0
uvicorn>=0.27.0
sqlmodel>=0.0.14
feedparser>=6.0.10
pyyaml>=6.0
```

**Step 2: 创建启动脚本**

```bash
#!/bin/bash
# scripts/start.sh
cd "/Users/adrian/Documents/dev/content factory/content source"

# 启动 API
uvicorn app.api.main:app --port 8800 &
API_PID=$!

# 启动前端
cd frontend && npm run dev &
FRONTEND_PID=$!

echo "API: http://localhost:8800"
echo "Frontend: http://localhost:5173"
echo "Press Ctrl+C to stop"

trap "kill $API_PID $FRONTEND_PID 2>/dev/null" EXIT
wait
```

**Step 3: Commit**

```bash
git add requirements.txt scripts/start.sh
git commit -m "feat: add requirements.txt and start script"
```

---

## 完成检查清单

- [ ] Task 1: 采集器集成 SQLite
- [ ] Task 2: Pipeline 模块
- [ ] Task 3: FastAPI 应用
- [ ] Task 4: React 前端初始化
- [ ] Task 5: API 客户端
- [ ] Task 6: Dashboard 组件
- [ ] Task 7: EntryList 组件
- [ ] Task 8: 主页面整合
- [ ] Task 9: launchd 定时任务
- [ ] Task 10: 启动脚本
