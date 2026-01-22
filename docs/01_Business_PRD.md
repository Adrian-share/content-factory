# Content Factory · GitHub Trending MVP — 业务需求说明

## 1. 项目概述
- **设计目的**：在本地自动订阅多个 GitHub Trending RSS（示例来源：mshibanami GitHubTrendingRSS），提供每日可信信息流，支持后续内容分析与扩展采集。方案对标 GitHub 成熟项目 `huchenme/github-trending-api` 的字段体系，保证与社区实践兼容。
- **解决的问题**：手动访问 Trending 页面效率低、缺少历史留存；多渠道 RSS 分散，缺乏统一标签、筛选与可追踪落盘。
- **目标用户**：内容研究者、技术编辑、自动化工程师，强调稳定高频浏览与二次加工需求。
- **使用场景**：每天 09:00 JST 自动拉取指定语言/周期的 Trending RSS，生成本地索引；用户通过前端页面快速浏览标题、链接、标签，并为深入分析挑选项目。

## 2. 功能需求详细说明
### 2.1 订阅源管理模块
- **功能点**：集中管理多条 GitHub Trending RSS（按语言、周期分类），可启用/停用，记录标签。
- **交互逻辑**：用户通过配置文件或设置面板选择 feed，系统在每日任务前读取，若失败需反馈日志。
- **核心展示项**：Feed ID、来源 URL、更新时间策略（daily/weekly）、默认标签。

### 2.2 数据采集与处理模块
- **功能点**：定时任务触发采集器，解析 RSS，抽取标题/链接/描述/语言/星数，并合成统一标签列表。
- **交互逻辑**：Scheduler → Pipeline → Collector → Normalizer；失败的 feed 记录 degraded 状态但不阻塞其他 feed。
- **核心展示项**：采集状态（成功/失败）、最新一次拉取时间、内容总量、异常日志。

### 2.3 内容展示（Sigma 经典版前端）
- **功能点**：提供最小可用页面，列出当天所有项目，支持按标签或来源筛选。
- **交互逻辑**：Vite + React 前端通过本地 FastAPI (`/api/entries`) 读取标准化 JSON，再按日期、来源、标签分组；点击标题打开 GitHub，标签用于筛选或视觉标记。
- **核心展示项**：项目标题、外链、标签 Chips、可选辅助信息（描述、语言、stars）。

### 2.4 输出与索引模块
- **功能点**：当天内容写入 data/YYYY-MM-DD 目录及 index.jsonl，保证可追溯；保留 raw 引用信息，同时将摘要写入 SQLite 供 API 查询。
- **交互逻辑**：Normalizer 统一格式 → Storage 写入 JSONL → FastAPI 读取 SQLite/JSON 提供 REST → (可选) Sync 触发 rclone 上传。
- **核心展示项**：日期目录、索引行数、各条内容的路径及标签、最新 run 状态。

## 3. 非功能性需求
- **性能**：单次每日任务须在 5 分钟内完成 GitHub RSS 拉取与索引生成（在 10 条 feed 下基准）。
- **稳定性**：任一 feed 失败不影响整体输出；任务状态需记录成功、失败、degraded。
- **安全性**：所有数据保存在本地用户目录，可选启用 rclone 同步；不上传凭据。
- **可扩展性**：采集器组件化，后续可添加 RSSHub、VBRS、音视频渠道，无需重写核心框架。
- **成本控制**：优先使用开源 RSS（GitHubTrendingRSS）与本地工具（launchd、SQLite），避免额外云成本。

## 4. 架构示意图
```mermaid
flowchart LR
  subgraph Sources
    GH[GitHub Trending RSS]
  end
  subgraph Runner
    SCH[launchd 定时器]
    PIPE[Python Pipeline]
  end
  subgraph Collector
    RSS[RSS 采集器]
  end
  subgraph Processor
    NORM[字段标准化]
    TAG[标签合成]
  end
  subgraph Storage
    DATA[data/YYYY-MM-DD]
    INDEX[index.jsonl]
  end
  subgraph API
    FASTAPI[本地 FastAPI /api]
  end
  subgraph Frontend
    UI[Σ 经典版前端]
  end
  GH --> SCH --> PIPE --> RSS --> NORM --> TAG --> DATA
  TAG --> INDEX --> FASTAPI
  DATA --> FASTAPI --> UI
```
