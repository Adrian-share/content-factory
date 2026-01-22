# Repository Guidelines / 仓库协作指南

## Project Structure & Module Organization / 项目结构与模块组织
- Keep the tree predictable: `src/` for Python automation (ETL, prompt builders, delivery) and subfolders per domain such as `src/pipelines/blog`.  
  保持目录可预测：`src/` 存放 Python 自动化代码（ETL、提示构建、交付），按业务域再拆子目录，例如 `src/pipelines/blog`。
- `content/` holds manuscripts, briefs, reusable prompts in kebab-case slugs like `content/product-launch/outline.md`.  
  `content/` 存文章、简要和可复用提示，目录名采用短横线格式（例 `content/product-launch/outline.md`）。
- `configs/` stores YAML/JSON run definitions mapping assets to models/parameters.  
  `configs/` 保存 YAML/JSON 的运行配置，用于描述内容资产与模型、参数的映射。
- `assets/` houses tone guides, personas, payload samples; large binaries stay elsewhere with links here.  
  `assets/` 放语气指南、人物设定、示例数据等，大文件请存外部位置并在此留链接。
- `tests/` mirrors `src/`, fixtures go under `tests/fixtures/`.  
  `tests/` 结构与 `src/` 对齐，公共样例集中在 `tests/fixtures/`。

## Build, Test, and Development Commands / 构建测试与开发命令
- `python -m venv .venv && source .venv/bin/activate`: create/activate the shared virtualenv.  
  建立并启用项目虚拟环境。
- `pip install -r requirements.txt`: refresh dependencies whenever they change.  
  依赖调整后运行，保持环境一致。
- `pytest -q`: fast unit suite before pushing.  
  推送前运行快速单测。
- `pytest --cov=src`: collect ≥80% coverage prior to PRs.  
  PR 前跑覆盖率（目标 ≥80%）。
- `python -m pipelines.generate configs/sample.yml`: dry-run a pipeline; swap config for other campaigns.  
  以不同配置重放内容流水线。  
  喜欢统一入口可在 `Makefile` 包装成 `make setup/test/run`。

## Coding Style & Naming Conventions / 代码风格与命名
- Target Python 3.11+, four-space indent, full type hints for public APIs.  
  要求 Python 3.11+、四空格缩进、对外函数注明类型。
- Run `ruff check` + `ruff format`（或 `black`） before commits.  
  提交前必须通过静态检查与格式化。
- Modules/files use `snake_case`; content folders use `kebab-case`; config keys stay lowercase with hyphen separators.  
  代码文件用蛇形命名，内容目录用短横线，配置键全小写并以连字符分隔。
- Split modules when exceeding ~300 lines or mixing concerns.  
  单文件超 300 行或职责混杂时拆分。

## Testing Guidelines / 测试规范
- Prefer pytest with parametrized cases; name files `test_<module>.py`.  
  采用 pytest + 参数化用例，文件命名 `test_<module>.py`。
- Store reusable payloads in `tests/fixtures/` and mock outbound network calls.  
  公共输入放在 `tests/fixtures/`，外部网络统一 mock。
- Every bugfix adds a regression test and fixture reproducing the issue.  
  修复缺陷时必须新增回归用例及对应样例。
- Document remaining gaps or manual QA steps inside the PR description.  
  未覆盖场景/需人工验证的部分在 PR 中说明。

## Commit & Pull Request Guidelines / 提交与 PR 规范
- Use imperative, scoped subjects like `pipelines: add brief validator`; wrap body at 72 chars.  
  提交标题用命令式并注明作用域，正文 72 列换行。
- PRs must state intent, risk/rollback, and evidence of lint/tests.  
  PR 描述需包含目的、风险/回滚方案、lint/测试结果。
- Link issues via `Fixes #id` or `Refs #id`; attach screenshots or sample payloads for content changes.  
  关联任务使用 `Fixes/Refs #编号`，内容变更需附截图或示例产物。

## Configuration & Secrets / 配置与密钥
- Keep `.env` local (gitignored) and read via `os.environ.get` with safe defaults in `src/settings.py`.  
  `.env` 仅本地存放并被 .gitignore，代码通过 `os.environ.get` 读取且设置安全默认值。
- Never commit API keys or customer data; scrub configs with placeholders such as `<<client_name>>`.  
  禁止提交密钥或客户数据，配置文件用占位符（如 `<<client_name>>`）。
- Share secrets through your vault/secret manager, not the repository.  
  密钥通过受控渠道分发，不得写入仓库。

## Context Layer & Task Rules / 上下文层与任务规则
- **Docs structure**: maintain `docs/` with four canonical files that seed every new chat.  
  文档体系：根目录下建立 `docs/`，包含四个核心文件供开局投喂。
  1. `01_Business_PRD.md` — business-only narrative (overview, module-level需求、非功能指标、Mermaid 架构)。用于项目初始化与业务咨询场景。  
     `01_Business_PRD.md`：纯业务描述，禁止出现代码/数据库/API 示例；结构含项目概述、模块拆解、非功能、架构图。
  2. `02_Tech_Contracts.md` — 技术契约，覆盖架构选型（前端 Flutter、后端 Nest.js、Drift+Supabase、OpenRouter）、API/Schema、前后端集成，任何编码前先加载。  
     `02_Tech_Contracts.md`：制定“法律条文”，约束 API、数据库、集成方式，是最重要的技术依据。
  3. `03_Design_System.md` — design system with palette (Hex)、Typography、Flutter(Material 3) 组件选型、布局草图。写 UI 前先查阅。  
     `03_Design_System.md`：界面规范，统一颜色、字体、组件与交互草图，写 Flutter UI 时必读。
  4. `04_Active_Context.md` — daily active context: 当前 Sprint/Task、已完成功能、已知 bug、最新目录树；每天收工更新，次日开工先投喂。  
     `04_Active_Context.md`：实时状态记录，防遗忘，需日更。
- **Atomic execution**: one task per chat, follow phase plan (Frontend Mock → Core Logic → Production Hardening).  
  原子化执行：一次对话只完成一个任务，遵循阶段策略（前端原型+Mock → 核心逻辑/后端 → 生产级加固）。
- **Phase 1 checklist**:  
  阶段一（前端+Mock）包含若干 Sprint：  
  - Sprint 1.1：`flutter create`、GoRouter+Riverpod、Design System、Asset 实体、MockAssetRepository。  
  - Sprint 1.2：Dashboard（用户概览、智能预警、分类网格、布局调试）。  
  - Sprint 1.3：Asset List（搜索栏、筛选 Tab、列表项布局）。  
  - Sprint 1.4：Asset Details（大图、字段展示、编辑/删除按钮、路由参数）。  
- **Phase 2 checklist**:  
  阶段二（核心业务与 AI）需在 `02_Tech_Contracts.md` 中定义 API，然后实现 Nest.js 服务、前端切换到真实 API，并加 JSON 容错/数据清洗。
- **Phase 3 checklist**:  
  阶段三（生产）：接入 Supabase/Clerk 认证、移除 Mock、进行 Release 构建与性能优化。
- Always cite GitHub references when reusing existing solutions (e.g., `huchenme/github-trending-api` for RSS 解析)。  
  借鉴 GitHub 成熟方案时务必在文档中注明来源，避免自定义未验证做法。
