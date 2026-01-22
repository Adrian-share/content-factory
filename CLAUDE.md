```
# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.
```

## Project Overview

Content Factory: 本地 RSS 内容聚合工具，用于收集 GitHub Trending 等信息源，支持优先级标记和前端展示。

## Architecture

```
采集层 (Python) → 存储层 (SQLite + JSONL) → API 层 (FastAPI) → 前端 (React)
```

- `app/collectors/` — RSS 采集器，使用 feedparser
- `app/models.py` — SQLModel 数据模型 (Entry, Run, FeedConfig)
- `app/database.py` — SQLite 连接
- `app/api/` — FastAPI REST 端点
- `frontend/` — Vite + React + TypeScript
- `config/feeds.yaml` — RSS 源配置

## Commands

```bash
# 环境设置
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 运行采集
python -m app collect

# 启动 API
uvicorn app.api.main:app --port 8800

# 启动前端
cd frontend && npm run dev

# 代码检查
ruff check && ruff format

# 一键启动（API + 前端）
./scripts/start.sh

# 前端构建
cd frontend && npm run build
```

## Architecture Details

### 数据模型

```python
# app/models.py
class Entry(SQLModel, table=True):
    id: str = Field(primary_key=True)
    title: str
    url: str
    description: Optional[str] = None
    language: Optional[str] = None
    stars: Optional[int] = None
    tags: str = "[]"  # JSON 数组
    source: str
    published_at: Optional[str] = None
    collected_at: str
    priority: int = Field(default=0)  # 0=未标记, 1=无用, 2=值得看, 3=收藏
    hash: Optional[str] = None

class Run(SQLModel, table=True):
    run_id: str = Field(primary_key=True)
    date: str
    status: str  # success/degraded/failed
    start_at: str
    end_at: Optional[str] = None
    entries_count: int = 0
    errors_count: int = 0

class FeedConfig(SQLModel, table=True):
    id: str = Field(primary_key=True)
    feed_url: str
    schedule: str  # daily/weekly
    tags: str = "[]"  # JSON 数组
    enabled: int = 1
```

### API 端点

| 方法 | 端点 | 说明 |
|------|------|------|
| GET | `/api/entries` | 查询内容条目，支持日期、来源、优先级筛选 |
| GET | `/api/entries/{entry_id}` | 获取单条内容详情 |
| PATCH | `/api/entries/priority` | 更新内容优先级 |
| GET | `/api/stats/summary` | 获取统计摘要 |
| POST | `/api/collect` | 触发采集任务 |

### 前端技术栈

- React 19 + TypeScript
- Vite 构建工具
- Tailwind CSS 样式
- TanStack React Query 数据管理
- Axios HTTP 客户端

## Key Files

| 文件 | 用途 |
|------|------|
| `app/pipeline.py` | 采集流程控制 |
| `app/collectors/github_trending.py` | GitHub Trending RSS 采集器 |
| `app/database.py` | 数据库连接和初始化 |
| `app/api/main.py` | FastAPI 应用入口 |
| `frontend/src/App.tsx` | React 应用根组件 |
| `config/feeds.yaml` | RSS 源配置文件 |
| `scripts/start.sh` | 一键启动脚本 |

## Invariants（不可变约束）

### 技术边界

| 层级 | 选型 | 禁止 |
|------|------|------|
| 存储 | SQLite + JSONL | PostgreSQL, MySQL, MongoDB |
| API | FastAPI (port 8800) | Django, Flask |
| 前端 | Vite + React + TypeScript | Next.js, SSR |
| 样式 | Tailwind CSS | Ant Design, MUI, 任何 UI 组件库 |
| 定时 | macOS launchd | cron, celery, APScheduler |
| 采集 | feedparser (RSS/Atom) | HTML 爬虫, Selenium |

### 优先级定义

- `0` = 未标记
- `1` = 无用
- `2` = 值得看
- `3` = 收藏

### API 响应格式

```json
{ "data": <payload>, "meta": {...}, "error": null }
```

## Current Phase（当前阶段）

**Phase:** MVP 已完成 ✅

**启动方式：**
```bash
# 方式 1: 使用启动脚本
./scripts/start.sh

# 方式 2: 手动启动
source .venv/bin/activate
uvicorn app.api.main:app --port 8800 &
cd frontend && npm run dev
```

## Context Files（上下文文件）

| 文件 | 用途 | 何时阅读 |
|------|------|----------|
| `docs/01_Business_PRD.md` | 业务需求 | 讨论功能时 |
| `docs/02_Tech_Contracts.md` | 技术契约 | 编码前必读，修改 API/Schema 前先更新 |
| `docs/03_Design_System.md` | UI 规范 | 写前端时 |
| `docs/plans/2026-01-22-rss-collector-mvp-impl.md` | 实现计划 | 执行任务时 |

## Working Rules（工作规则）

- 一次对话只处理一个任务
- 修改 API/Schema 前先更新 `02_Tech_Contracts.md`
- 借鉴 GitHub 成熟方案时标注来源
- Python 3.11+，四空格缩进，公开 API 需类型注解
- 提交格式：`scope: imperative message`
