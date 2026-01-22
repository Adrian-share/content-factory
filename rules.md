# 规则总览

## 上下文工程（Context Layer）
- 在根目录维护 `docs/01_Business_PRD.md`、`02_Tech_Contracts.md`、`03_Design_System.md`、`04_Active_Context.md` 四份核心文档。
- `01_Business_PRD.md`：只描述业务（项目概述、模块拆解、非功能、Mermaid 架构），严禁出现代码、数据库、API 示例。项目初始化或讨论业务逻辑时投喂。
- `02_Tech_Contracts.md`：约定技术选型、API 规范、数据 Schema、前后端集成，任何编码改动前先确认此文件并在变更前更新。
- `03_Design_System.md`：统一色彩、字体、组件库与布局草图（目前占位，准备 UI 时补全）。
- `04_Active_Context.md`：记录当日进度（当前任务、已完成功能、已知 Bug、最新目录树）；每天收工更新，第二天开工先阅读。

## 原子化执行（Atomic Execution）
- 一次对话只处理一个任务，完成并验证后再进入下一个。
- 阶段顺序：Phase 1 前端原型 + Mock → Phase 2 核心逻辑/后端/API → Phase 3 生产加固（认证、同步、发布）。
- Phase 1 Sprint 列表：
  - Sprint 1.1：项目初始化、路由/状态（GoRouter+Riverpod 或对等方案）、Design System、Asset 实体与 Mock 仓库。
  - Sprint 1.2：Dashboard（用户概览、智能预警区、分类统计网格、不同屏幕适配）。
  - Sprint 1.3：资产列表页（搜索栏样式、筛选 Tab、列表项布局、滚动表现）。
  - Sprint 1.4：资产详情页（大图、字段、编辑/删除按钮、路由参数传递）。
- Phase 2：在 `02_Tech_Contracts.md` 定义 API → 实现后端服务 → 前端切换到真实 API → 加 JSON 容错与数据清洗。
- Phase 3：启用认证（如 Supabase/Clerk）、移除所有 Mock、执行 Release 构建并优化性能。

## 引用外部方案
- 优先选用 GitHub 上成熟项目作为实现参考（如 `huchenme/github-trending-api`），并在文档中标注来源，避免凭空自造。

## 协作礼仪
- 尽量保持双语说明，特别是协作指南（如 `AGENTS.md`）。
- 开始编码前先阅读对应上下文文档，保持信息同步。
- 每次工作完成后更新 `04_Active_Context.md`，写明进展、阻塞、目录结构。
- 引入新组件/服务/端点前，务必先修改 `02_Tech_Contracts.md` 并获批，再落地实现。
