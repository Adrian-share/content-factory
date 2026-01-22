# 03_Design_System.md — 设计规范（MVP）

> 目标：为本地网页（Vite + React + Tailwind）提供统一的视觉语言，确保 Dashboard / Entries / Feeds 等页面在 Phase 1 就具备一致体验。

## 1. 色彩系统（Hex）
| Token | Hex | 用途 |
| --- | --- | --- |
| `--color-primary` | `#2563EB` | 主要交互色（按钮、链接、Tag 重点态） |
| `--color-primary-hover` | `#1D4ED8` | 悬停/按下态 |
| `--color-accent` | `#F97316` | 警示与智能预警区强调 |
| `--color-success` | `#22C55E` | 成功/同步完成提示 |
| `--color-warning` | `#FACC15` | 轻度提醒（即将到期） |
| `--color-danger` | `#DC2626` | 严重错误、失败状态 |
| `--color-bg` | `#0F172A` | 背景（深色系，便于突出内容卡片） |
| `--color-surface` | `#1E293B` | 面板/卡片背景 |
| `--color-border` | `#334155` | 边框/分割线 |
| `--color-text-primary` | `#F8FAFC` | 主文本 |
| `--color-text-secondary` | `#94A3B8` | 次级信息（标签、时间） |

Tailwind 建议映射：`primary=blue-600`、`accent=orange-500`、`surface=slate-800`，同时自定义 CSS 变量方便主题切换。

## 2. 字体排版（Typography）
- **字体族**：`"Inter", "SF Pro Display", "PingFang SC", system-ui, sans-serif`。
- **层级**：
  | 名称 | 用途 | 字重 | 字号 | 行高 |
  | --- | --- | --- | --- | --- |
  | `Display` | 页面顶级标题（Dashboard Hero） | 600 | 32px | 40px |
  | `Heading` | 区块标题、卡片标题 | 600 | 24px | 32px |
  | `Subheading` | 列表标题、标签区标题 | 500 | 18px | 26px |
  | `Body` | 正文内容、描述 | 400 | 16px | 24px |
  | `Caption` | 时间戳、辅助文字 | 400 | 14px | 20px |
  | `Mono` | JSON、路径展示 | 500 | 13px | 20px (`"JetBrains Mono", "SFMono"`) |
- 文案原则：标题保持动宾结构（如“智能预警区”），按钮使用动词（“触发采集”）。

## 3. 布局与组件
### 3.1 栅格与间距
- 根容器最大宽度 1200px，左右留白 24px；移动端 margin 16px。
- 基础间距单位 8px，组合出 16/24/32 等标准值。
- 卡片圆角 16px，阴影 `0 12px 24px rgba(15,23,42,0.4)`。

### 3.2 关键组件
1. **App Shell**：左侧 64px 导航栏（Logo、主菜单、设置按钮），右侧内容区域滚动。
2. **Top Bar**：显示日期/来源筛选器 + “立即采集”按钮；移动端折叠为 Drawer。
3. **Metric Card**：
   - 结构：图标圆形背景 + 数值 + 标签。
   - 数值使用 `Heading` 字体，标签用 `Caption`。
4. **Entry Card/List Row**：
   - 包含标题（可点击）、描述、标签 Chips、来源图标、时间。
   - 标签使用描边样式，颜色取决于 `tags`（默认 `primary`）。
5. **Alert Banner**：背景使用 `--color-accent` 或 `--color-warning`，左侧 icon + 文本 + CTA。

### 3.3 交互与状态
- 按钮分 Primary（实心）、Secondary（描边）、Ghost（三态：默认/hover/disabled）。
- Loading 使用半透明骨架或 Spinner，不遮挡整个页面。
- Error 以 Toast + Inline Feedback 同时呈现（例如“采集失败，请重试”）。

## 4. 图标与插画
- 图标集：Heroicons 24px（Tailwind 官方），统一描边风格。
- 自定义来源图标（GitHub、RSS 等）建议使用品牌色并放在圆形 32px 容器。

## 5. 响应式规则
- <=768px：Top Bar 折叠、导航变 Drawer、卡片堆叠。
- 769-1199px：两列布局（左 2/3 内容，右 1/3 预警/统计）。
- >=1200px：三列（主列表、预警区、侧栏统计）。

> 后续若切换到 Flutter 等其他栈，可以复用同一色彩与排版体系，只需在对应平台映射组件即可。
