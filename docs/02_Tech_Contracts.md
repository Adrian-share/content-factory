# 02_Tech_Contracts.md — 技术契约（Context Layer MVP）

> 本文件定义本地网页版本所需的技术栈、接口契约、数据结构与前后端协作原则。任何编码或评审前，请先校对此处约束。

## 1. 技术架构与选型
本项目定位为“本地运行的资讯聚合网页”，强调离线可控、可扩展。整体拆为三层：采集层、API 层、前端展示层。

| 层级 | 技术选型 | 选择理由 |
| --- | --- | --- |
| 采集层 | **Python 3.11 + Typer CLI + feedparser** | 复用现有 Python 生态、轻松解析 RSS/HTML，便于编排 launchd/cron。|
| API 层 | **FastAPI + Uvicorn** | 轻量、类型友好、内置 OpenAPI，适合本地服务 JSON 数据并托管静态文件。|
| 数据存储 | **SQLite + SQLModel** | 单文件数据库，支持去重索引（processed_items）、运行记录（runs），零依赖部署。|
| 前端 | **Vite + React + TypeScript + TanStack Router/Query + Tailwind CSS** | 构建速度快、生态成熟，便于本地调试与未来扩展成 PWA。|
| 静态文件 | **JSONL + Markdown under `data/YYYY-MM-DD/`** | 采集结果仍以文件落盘，API 层读取并提供查询。|

> 非核心组件（OpenRouter、云端数据库等）在 MVP 中不启用，后续需要时再追加契约。

## 2. API 规范（OpenAPI 摘要）
- **Base URL**：`http://localhost:8800/api`（可在 `.env` 中覆盖）。
- **Headers**：默认无鉴权；若未来加入 auth，将以 `Authorization: Bearer <token>` 为统一格式。
- **响应包装**：`{ "data": <payload>, "meta": {...}, "error": null }`；错误时 `data=null`、`error={code,message}`。
- **时间**：ISO8601，统一以 JST（UTC+9）存储。

### 2.1 端点定义
1. `GET /feeds`
   - 说明：返回当前启用的 RSS 源配置。
   - 响应：
   ```json
   {
     "data": [
       {
         "id": "github_trending_all_weekly",
         "feed_url": "https://.../all.xml",
         "schedule": "weekly",
         "tags": ["github", "weekly"],
         "enabled": true
       }
     ],
     "meta": {"count": 2},
     "error": null
   }
   ```

2. `POST /collect`
   - 说明：触发一次采集，参数可指定 `feed_id`、`date`（默认 today）。
   - 请求：`{ "feed_id": "github_trending_all_weekly", "date": "2024-05-12" }`
   - 响应：`{ "data": {"status": "queued", "run_id": "run_20240512_01"}, "meta": {}, "error": null }`

3. `GET /entries`
   - 说明：按日期/来源查询标准化后的条目，用于前端列表。
   - Query：`date`, `source`, `tag`, `type`
   - 响应中的单条记录：
   ```json
   {
     "id": "rss:github_trending_all_weekly:open_gpt_tools",
     "title": "open-gpt-tools",
     "url": "https://github.com/...",
     "description": "Toolkit ...",
     "tags": ["github", "weekly", "python"],
     "language": "Python",
     "stars": 1200,
     "published_at": "2024-05-12T00:00:00+09:00",
     "collected_at": "2024-05-12T09:00:00+09:00",
     "source": "github_trending_all_weekly",
     "ai_summary": "项目提供了一个现代化的 React UI 组件库...",
     "ai_tags": ["react", "ui", "component"],
     "ai_score": 85,
     "ai_category": "前端开发",
     "ai_analysis": "详细分析...",
     "ai_processed_at": "2024-05-12T09:00:00+09:00",
     "ai_model_used": "doubao-pro",
     "ai_cost": 0.015
   }
   ```

4. `GET /entries/{id}`
   - 说明：返回单条条目的完整 JSON（含 raw_ref、hash）。

5. `GET /runs`
   - 说明：分页列出采集运行记录，包括状态、耗时、错误摘要。

6. `GET /stats/summary`
   - 说明：提供 Sigma 页面顶部所需的聚合指标（今日条数、来源分布、标签热度）。

7. `POST /analyze/entry/{entry_id}`
   - 说明：分析单个条目，生成 AI 摘要、标签、评分和分类。
   - 参数：`entry_id`（条目 ID），`model`（可选，分析模型）
   - 响应：
   ```json
   {
     "data": {
       "entry_id": "rss:github_trending_all_weekly:open_gpt_tools",
       "ai_summary": "项目提供了一个现代化的 React UI 组件库...",
       "ai_tags": ["react", "ui", "component"],
       "ai_score": 85,
       "ai_category": "前端开发",
       "ai_model_used": "doubao-pro",
       "ai_cost": 0.015
     },
     "meta": {},
     "error": null
   }
   ```

8. `POST /analyze/batch`
   - 说明：批量分析条目，生成 AI 摘要、标签、评分和分类。
   - 请求：`{ "entry_ids": ["id1", "id2"], "model": "doubao-light" }`
   - 响应：
   ```json
   {
     "data": {
       "total_entries": 10,
       "analyzed_entries": 8,
       "cost": 0.12,
       "processing_time": 15.2
     },
     "meta": {},
     "error": null
   }
   ```

所有端点由 FastAPI 自动暴露 Swagger（`/docs`），且必须同步更新此文件的定义。

## 3. 数据 Schema
### 3.1 SQLite 表
| 表 | 字段 | 类型 | 说明 |
| --- | --- | --- | --- |
| `processed_items` | `id` TEXT PK | 条目唯一 ID（`rss:<feed>:<guid>`） |
|  | `source` TEXT | feed ID |
|  | `published_at` TEXT | ISO8601 |
|  | `collected_at` TEXT | ISO8601 |
|  | `hash` TEXT | sha256 校验 |
|  | `status` TEXT | success / skipped / failed |
| `runs` | `run_id` TEXT PK | 运行编号 |
|  | `date` TEXT | 运行目标日期 |
|  | `start_at`/`end_at` TEXT | 时间戳 |
|  | `status` TEXT | success / degraded / failed |
|  | `errors_count` INTEGER | 错误数量 |
| `feeds` | `id` TEXT PK | 冗余存储配置，便于 API 查询 |
|  | `feed_url` TEXT |  |
|  | `schedule` TEXT | daily/weekly |
|  | `tags` TEXT | JSON 字符串 |
|  | `enabled` INTEGER | 0/1 |

### 3.2 文件结构
```
data/
  2024-05-12/
    github_trending_all_weekly.jsonl  # 一行一个条目
    index.jsonl                      # 汇总所有来源
    meta.json                        # run info +统计
```
每条 JSON 需符合“文章 schema”（见 AGENTS.md/PRD），新增字段前先在此登记。

## 4. 前后端集成设计
1. **数据流**：Python 采集器 ← feeds.yaml → 写入 data/ 与 SQLite → FastAPI 读取 SQLite/JSON → 提供 REST → React 前端消费。
2. **Mock 策略**：
   - Phase 1（UI 原型）：React 直接读取 `public/mock/index.json`，使用 TanStack Query 的 `mockClient`；此阶段不依赖 API。
   - Phase 2：将 Query Client 指向 `http://localhost:8800/api`，并通过 `.env.local` 控制 BaseURL；若 API 不可用则回退 Mock。
3. **前端形态**：
   - 页面：`Dashboard`（今日指标 + 智能预警）、`Feeds` 管理、`Entries` 列表、`EntryDetails`。
   - 数据模型：`Entry`, `Feed`, `RunSummary`，均与 API schema 等价。
4. **错误处理**：API 返回 `error.code` 时，React Global Error Boundary 将提示（toast/banner）。`collect` 任务以乐观 UI 表示“排队中”。
5. **扩展点**：
   - 若未来接入其他渠道（X、WeChat 等），仅需在 `feeds.yaml` 添加配置、在 Python 采集器新增 Processor，然后 API 自动暴露；前端只要根据 `tags/source` 渲染即可。
   - 若要启用 AI（如自动摘要），需在此文档新增“AI 服务”章节并定义端点，再实装。

## 5. AI 服务规范

### 5.1 服务提供商
| 提供商 | 用途 | 配置文件 |
|--------|------|----------|
| 火山引擎 Ark | 文本分析、摘要、评分 | `config/ai_config.yaml` |

### 5.2 模型配置
| 模型别名 | Endpoint ID | 用途 |
|----------|-------------|------|
| `doubao-pro` | `ep-m-20260109105434-7ctqf` | 评分、详细分析 |
| `doubao-lite` | `ep-m-20260109105434-ssltn` | 摘要、标签提取 |
| `deepseek-r1` | `ep-m-20260109140845-8llf9` | 复杂推理 |
| `deepseek-v3` | `ep-m-20251223160443-xhb7r` | 文本生成 |
| `doubao-vision` | `ep-m-20260109105434-cgw5s` | 视觉理解 |

### 5.3 分析器输入输出规范

#### SummaryAnalyzer（摘要生成）
```yaml
Input:
  entry:
    title: string        # 必填
    description: string  # 可选
    tags: string         # JSON 数组字符串
    stars: int           # 可选
Output:
  summary: string        # ≤100字中文摘要
Model: doubao-lite
```

#### TagAnalyzer（标签提取）
```yaml
Input:
  entry:
    title: string
    description: string
    tags: string         # 现有标签
Output:
  tags: string           # JSON 数组，3-5个英文标签
Model: doubao-lite
```

#### ScoreAnalyzer（质量评分）
```yaml
Input:
  entry:
    title: string
    description: string
    tags: string
    stars: int
Output:
  score: float           # 0-100分
Model: doubao-pro
Dimensions:
  - 技术创新性 (30%)
  - 实用性 (25%)
  - 项目成熟度 (20%)
  - 学习价值 (15%)
  - 可维护性 (10%)
```

### 5.4 成本控制
| 参数 | 值 | 说明 |
|------|-----|------|
| `daily_budget` | 10.0 元 | 每日预算上限 |
| `daily_limit` | 1000 次 | 每日分析次数上限 |
| `concurrent_requests` | 5 | 并发请求数 |

### 5.5 错误处理
- API 调用失败时重试 3 次，间隔 1 秒
- 超过预算时返回 `429 Too Many Requests`
- 非英文内容返回 `400 Bad Request`

> 任何新增接口、字段或架构组件（包括引入 AI 服务、云端数据库等），请先编辑本文件并获批后再开发。
