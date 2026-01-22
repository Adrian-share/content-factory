# Content Factory · RSS Collector MVP 设计文档

> 创建日期：2026-01-22

## 1. 需求总结

**核心痛点：** AI 资讯太多，需要本地运行的内容收集和订阅管理工具。

**MVP 范围：**
- 收集 GitHub Trending RSS
- 固定格式输出（SQLite + JSONL）
- 前端展示 + 筛选 + 统计
- 支持优先级标记

**优先级定义：**
- `0` = 未标记（默认）
- `1` = 无用
- `2` = 值得看
- `3` = 收藏

---

## 2. 整体架构

```
┌─────────────────────────────────────────────────────────┐
│                    Content Factory MVP                   │
├─────────────────────────────────────────────────────────┤
│  ┌──────────┐    ┌──────────┐    ┌──────────────────┐  │
│  │  RSS源   │───▶│ 采集器   │───▶│ SQLite + JSONL   │  │
│  │ (GitHub) │    │ (Python) │    │    (存储层)       │  │
│  └──────────┘    └──────────┘    └────────┬─────────┘  │
│                                           │             │
│                                           ▼             │
│                                    ┌──────────────┐     │
│                                    │   FastAPI    │     │
│                                    │  (REST API)  │     │
│                                    └──────┬───────┘     │
│                                           │             │
│                                           ▼             │
│                                    ┌──────────────┐     │
│                                    │ React 前端   │     │
│                                    │ (Dashboard)  │     │
│                                    └──────────────┘     │
└─────────────────────────────────────────────────────────┘
```

**三层结构：**
1. **采集层** — Python 脚本，定时拉取 RSS，解析后写入存储
2. **API 层** — FastAPI 提供 REST 接口，供前端查询和更新优先级
3. **展示层** — React 前端，显示 Dashboard + 列表 + 筛选

**触发方式：**
- 生产：launchd 每天定时执行
- 测试：命令行 `python -m app.collect` 或 API `POST /collect`

---

## 3. 数据模型

### 3.1 SQLite 表结构

```sql
-- 条目表（核心）
entries (
    id          TEXT PRIMARY KEY,  -- "rss:github_trending_python_daily:repo_name"
    title       TEXT NOT NULL,
    url         TEXT NOT NULL,
    description TEXT,
    language    TEXT,              -- 编程语言
    stars       INTEGER,
    tags        TEXT,              -- JSON 数组 ["github", "python", "daily"]
    source      TEXT,              -- feed ID
    published_at TEXT,             -- ISO8601
    collected_at TEXT,             -- ISO8601
    priority    INTEGER DEFAULT 0  -- 0=未标记, 1=无用, 2=值得看, 3=收藏
)

-- 采集运行记录
runs (
    run_id      TEXT PRIMARY KEY,
    date        TEXT,
    status      TEXT,              -- success/degraded/failed
    start_at    TEXT,
    end_at      TEXT,
    entries_count INTEGER,
    errors_count INTEGER
)

-- Feed 配置（从 YAML 同步）
feeds (
    id          TEXT PRIMARY KEY,
    feed_url    TEXT,
    schedule    TEXT,              -- daily/weekly
    tags        TEXT,              -- JSON
    enabled     INTEGER
)
```

### 3.2 JSONL 备份格式

```
data/2024-05-12/
├── index.jsonl          # 所有条目，一行一条
├── meta.json            # 运行信息 + 统计
└── github_trending_*.jsonl  # 按来源分文件（可选）
```

---

## 4. API 端点

**Base URL:** `http://localhost:8800/api`

| 方法 | 端点 | 说明 |
|------|------|------|
| GET | `/entries` | 查询条目列表，支持筛选 |
| GET | `/entries/{id}` | 获取单条详情 |
| PATCH | `/entries/{id}/priority` | 更新优先级 |
| GET | `/feeds` | 获取 RSS 源配置 |
| POST | `/collect` | 手动触发采集 |
| GET | `/runs` | 查看采集运行记录 |
| GET | `/stats/summary` | Dashboard 统计数据 |

**响应格式统一：**
```json
{
  "data": <payload>,
  "meta": {"count": 45},
  "error": null
}
```

---

## 5. 前端页面

```
┌─────────────────────────────────────────────────────────┐
│  Content Factory                        [手动采集按钮]   │
├─────────────────────────────────────────────────────────┤
│  Dashboard 统计区                                        │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐   │
│  │ 今日总数  │ │ 值得看   │ │ 已收藏   │ │ 未标记   │   │
│  │    45    │ │    8     │ │    2     │ │   30     │   │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘   │
├─────────────────────────────────────────────────────────┤
│  筛选栏                                                  │
│  [日期选择] [来源下拉] [优先级筛选] [标签筛选]            │
├─────────────────────────────────────────────────────────┤
│  条目列表                                                │
│  ┌─────────────────────────────────────────────────────┐│
│  │ ★ repo-name                           [1] [2] [3]  ││
│  │ 描述文字...                                         ││
│  │ 🏷 python, daily  ⭐ 1.2k                           ││
│  └─────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────┘
```

**交互说明：**
- 点击标题 → 新标签页打开 GitHub
- 点击 [1][2][3] 按钮 → 设置优先级，即时保存
- 筛选条件变化 → 实时更新列表
- 手动采集按钮 → 触发 `POST /collect`，显示进度

**技术栈：**
- Vite + React + TypeScript
- TanStack Query（数据获取）
- TanStack Router（路由）
- Tailwind CSS（样式）

---

## 6. 目录结构

```
content-source/
├── app/
│   ├── __init__.py
│   ├── collectors/
│   │   ├── __init__.py
│   │   └── rss.py           # RSS 采集器
│   ├── models.py            # SQLModel 数据模型
│   ├── database.py          # SQLite 连接
│   ├── pipeline.py          # 采集流程编排
│   └── api/
│       ├── __init__.py
│       ├── main.py          # FastAPI 入口
│       ├── routes/
│       │   ├── entries.py
│       │   ├── feeds.py
│       │   └── stats.py
│       └── schemas.py       # Pydantic 响应模型
├── frontend/
│   ├── src/
│   │   ├── App.tsx
│   │   ├── components/
│   │   ├── pages/
│   │   └── api/
│   ├── package.json
│   └── vite.config.ts
├── config/
│   └── feeds.yaml
├── data/                    # JSONL 输出目录
├── docs/
└── requirements.txt
```

---

## 7. 实现顺序

**Phase 1（MVP）：**
1. 采集器 — RSS 解析 + SQLite 写入 + JSONL 输出
2. API 层 — FastAPI 端点实现
3. 前端 — React Dashboard + 列表 + 优先级交互
4. 定时任务 — launchd plist 配置
