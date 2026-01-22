# AI 内容分析功能实现计划

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 为 Content Factory 引入 AI 内容分析功能，提供 GitHub 项目的 30 秒摘要、智能评分、标签识别和分类功能。

**Architecture:** 采用分层架构，AI 分析层独立于采集层，支持智能模型选择和成本控制。使用火山引擎 SDK 进行文本分析，数据存储在 SQLite 中。

**Tech Stack:** Python 3.11+, FastAPI, 火山引擎 SDK, SQLModel, React 19, TypeScript, Tailwind CSS.

---

## 第一阶段：基础设施建设

### Task 1: 创建分析器基础架构

**Files:**
- Create: `app/analyzers/__init__.py`
- Create: `app/analyzers/base.py`
- Create: `app/analyzers/volcengine/config.py`
- Create: `app/analyzers/volcengine/client.py`

**Step 1: 创建分析器基类**

```python
# app/analyzers/base.py
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

class BaseAnalyzer(ABC):
    @abstractmethod
    def analyze(self, entry: Dict[str, Any]) -> Dict[str, Any]:
        pass

    def _validate_entry(self, entry: Dict[str, Any]) -> bool:
        required_fields = ["title", "description", "tags"]
        return all(field in entry and entry[field] for field in required_fields)
```

**Step 2: 创建火山引擎配置**

```python
# app/analyzers/volcengine/config.py
from pydantic import BaseSettings

class VolcengineConfig(BaseSettings):
    api_key: str = ""
    secret_key: str = ""
    region: str = "cn-north-1"
    timeout: int = 30
    max_retries: int = 3

    class Config:
        env_prefix = "VOLCENGINE_"
```

**Step 3: 创建火山引擎客户端**

```python
# app/analyzers/volcengine/client.py
import time
from typing import Any, Dict
from volcengine.ark import Ark

from .config import VolcengineConfig

class VolcengineClient:
    def __init__(self, config: VolcengineConfig = None):
        self.config = config or VolcengineConfig()
        self.client = Ark(
            api_key=self.config.api_key,
            api_secret=self.config.secret_key
        )

    def chat_completion(self, model: str, messages: list, max_tokens: int = 1024):
        for attempt in range(self.config.max_retries):
            try:
                response = self.client.chat.completions.create(
                    model=model,
                    messages=messages,
                    max_tokens=max_tokens,
                    temperature=0.3
                )
                return response.choices[0].message.content
            except Exception as e:
                if attempt == self.config.max_retries - 1:
                    raise e
                time.sleep(1)
```

**Step 4: 初始化分析器包**

```python
# app/analyzers/__init__.py
"""AI 内容分析器模块。"""
from .base import BaseAnalyzer
from .volcengine.client import VolcengineClient
from .volcengine.config import VolcengineConfig

__all__ = ["BaseAnalyzer", "VolcengineClient", "VolcengineConfig"]
```

**Step 5: 安装依赖**

Run: `pip install volcengine`

**Step 6: 提交**

```bash
git add app/analyzers/
git commit -m "feat: 创建 AI 分析器基础架构"
```

---

### Task 2: 扩展数据模型

**Files:**
- Modify: `app/models.py`

**Step 1: 更新 Entry 模型**

```python
# app/models.py
class Entry(SQLModel, table=True):
    id: str = Field(primary_key=True)
    title: str
    url: str
    description: Optional[str] = None
    language: Optional[str] = None
    stars: Optional[int] = None
    tags: str = "[]"
    source: str
    published_at: Optional[str] = None
    collected_at: str
    priority: int = Field(default=0)
    hash: Optional[str] = None

    # AI 分析字段
    ai_summary: Optional[str] = None        # AI 生成的30秒摘要
    ai_tags: str = "[]"                     # AI 生成的标签（JSON 数组）
    ai_score: Optional[float] = None        # AI 评分（0-100分）
    ai_category: Optional[str] = None       # 内容类别
    ai_analysis: Optional[str] = None       # 详细分析
    ai_processed_at: Optional[str] = None   # 分析时间
    ai_model_used: Optional[str] = None     # 使用的模型
    ai_cost: Optional[float] = None         # 分析成本（元）
```

**Step 2: 创建迁移脚本**

Run: `alembic revision --autogenerate -m "Add AI analysis fields"`

**Step 3: 应用迁移**

Run: `alembic upgrade head`

**Step 4: 提交**

```bash
git add app/models.py
git commit -m "feat: 扩展数据模型支持 AI 分析"
```

---

### Task 3: 创建 API 接口

**Files:**
- Create: `app/api/analysis.py`
- Modify: `app/api/schemas.py`

**Step 1: 创建分析接口**

```python
# app/api/analysis.py
from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session

from app.database import get_session
from app.models import Entry
from app.analyzers import VolcengineClient
from app.analyzers.language_detector import is_english_content
from app.analyzers.model_selector import select_model
from app.analyzers.summary_analyzer import SummaryAnalyzer
from app.analyzers.tag_analyzer import TagAnalyzer
from app.analyzers.score_analyzer import ScoreAnalyzer
from app.api.schemas import ApiResponse

router = APIRouter()

@router.post("/analyze/entry/{entry_id}")
async def analyze_entry(entry_id: str, model: Optional[str] = None, session: Session = Depends(get_session)):
    entry = session.get(Entry, entry_id)
    if not entry:
        raise HTTPException(status_code=404, detail="Entry not found")

    if not is_english_content(entry.title + " " + (entry.description or "")):
        raise HTTPException(status_code=400, detail="Only English content is supported")

    if not model:
        model = select_model(entry)
        if model == "skip":
            raise HTTPException(status_code=400, detail="Content is not suitable for analysis")

    client = VolcengineClient()

    analyzer = SummaryAnalyzer(client)
    ai_summary = analyzer.analyze(entry)

    analyzer = TagAnalyzer(client)
    ai_tags = analyzer.analyze(entry)

    analyzer = ScoreAnalyzer(client)
    ai_score = analyzer.analyze(entry)

    entry.ai_summary = ai_summary
    entry.ai_tags = ai_tags
    entry.ai_score = ai_score
    entry.ai_model_used = model
    entry.ai_processed_at = datetime.now(timezone.utc).isoformat()

    session.commit()
    session.refresh(entry)

    return ApiResponse(data=entry)

@router.post("/analyze/batch")
async def analyze_batch(entry_ids: List[str], session: Session = Depends(get_session)):
    processed = []
    skipped = []

    for entry_id in entry_ids:
        try:
            # 实现批量分析逻辑
            processed.append(entry_id)
        except Exception:
            skipped.append(entry_id)

    return ApiResponse(data={"processed": processed, "skipped": skipped})
```

**Step 2: 更新 API 架构**

```python
# app/api/schemas.py
from typing import Any, Generic, List, Optional, TypeVar
from pydantic import BaseModel, Field

from app.models import Entry

T = TypeVar('T')

class ApiResponse(BaseModel, Generic[T]):
    data: T
    meta: Optional[dict] = Field(default_factory=dict)
    error: Optional[str] = None

class BatchAnalyzeRequest(BaseModel):
    entry_ids: List[str]

class BatchAnalyzeResponse(BaseModel):
    processed: List[str]
    skipped: List[str]
```

**Step 3: 提交**

```bash
git add app/api/analysis.py app/api/schemas.py
git commit -m "feat: 创建 AI 分析 API 接口"
```

---

## 第二阶段：核心功能实现

### Task 4: 实现语言检测

**Files:**
- Create: `app/analyzers/language_detector.py`

**Step 1: 实现英文内容检测**

```python
# app/analyzers/language_detector.py
import re
from typing import Any

def is_english_content(text: str) -> bool:
    """检测文本是否主要由英文组成"""
    if not text or len(text.strip()) < 10:
        return False

    # 移除 HTML 标签
    clean_text = re.sub(r'<[^>]+>', '', text)

    # 统计英文字符比例
    english_chars = re.findall(r'[a-zA-Z\s]', clean_text)
    total_chars = len(clean_text.strip())

    if total_chars == 0:
        return False

    english_ratio = len(english_chars) / total_chars

    return english_ratio >= 0.7

def extract_language_info(entry: Any) -> str:
    """从条目信息中提取语言信息"""
    if hasattr(entry, 'language') and entry.language:
        return entry.language

    # 尝试从标签中提取语言
    if hasattr(entry, 'tags') and entry.tags:
        language_patterns = ['python', 'javascript', 'java', 'go', 'rust']
        for tag in entry.tags:
            for lang in language_patterns:
                if lang in tag.lower():
                    return lang.capitalize()

    return 'Unknown'
```

**Step 2: 测试语言检测**

```python
# tests/analyzers/test_language_detector.py
import pytest
from app.analyzers.language_detector import is_english_content

def test_english_content():
    assert is_english_content("A Python library for data analysis") == True
    assert is_english_content("一个数据分析的 Python 库") == False
    assert is_english_content("这是中文内容") == False
    assert is_english_content("12345 numbers only") == False
```

**Step 3: 运行测试**

Run: `pytest tests/analyzers/test_language_detector.py -v`

**Step 4: 提交**

```bash
git add app/analyzers/language_detector.py tests/analyzers/test_language_detector.py
git commit -m "feat: 实现英文内容检测"
```

---

### Task 5: 实现摘要生成

**Files:**
- Create: `app/analyzers/summary_analyzer.py`
- Create: `config/prompts/summary.txt`

**Step 1: 创建摘要生成器**

```python
# app/analyzers/summary_analyzer.py
from typing import Any, Dict
from app.analyzers.base import BaseAnalyzer
from app.analyzers.volcengine.client import VolcengineClient

class SummaryAnalyzer(BaseAnalyzer):
    def __init__(self, client: VolcengineClient):
        self.client = client

    def analyze(self, entry: Any) -> str:
        prompt = """请分析以下 GitHub 项目内容，生成一个简短的摘要（≤100字），重点回答：
1. 项目的核心功能是什么？
2. 解决了什么问题？
3. 有什么特色亮点？

内容信息：
标题：{title}
描述：{description}
标签：{tags}
星标：{stars}

要求：
- 使用中文自然语言
- 简洁明了，无冗余信息
- 适合快速阅读（30秒内）
""".format(
            title=entry.title,
            description=entry.description or "",
            tags=entry.tags or "[]",
            stars=entry.stars or 0
        )

        response = self.client.chat_completion(
            model="doubao-light",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=200
        )

        return response.strip()
```

**Step 2: 创建 Prompt 文件**

```text
# config/prompts/summary.txt
请分析以下 GitHub 项目内容，生成一个简短的摘要（≤100字），重点回答：
1. 项目的核心功能是什么？
2. 解决了什么问题？
3. 有什么特色亮点？

内容信息：
标题：{title}
描述：{description}
标签：{tags}
星标：{stars}

要求：
- 使用中文自然语言
- 简洁明了，无冗余信息
- 适合快速阅读（30秒内）
```

**Step 3: 测试摘要生成**

```python
# tests/analyzers/test_summary_analyzer.py
import pytest
from unittest.mock import Mock, patch
from app.analyzers.summary_analyzer import SummaryAnalyzer

def test_summary_analyzer():
    mock_client = Mock()
    mock_client.chat_completion.return_value = "一个用于数据可视化的 Python 库，提供简单易用的 API 和丰富的图表类型。"

    analyzer = SummaryAnalyzer(mock_client)

    entry = Mock()
    entry.title = "DataVisualizer"
    entry.description = "A Python library for data visualization with simple API and rich chart types"
    entry.tags = ["python", "data", "visualization"]
    entry.stars = 1000

    result = analyzer.analyze(entry)
    assert len(result) < 100
    assert "数据可视化" in result
```

**Step 4: 运行测试**

Run: `pytest tests/analyzers/test_summary_analyzer.py -v`

**Step 5: 提交**

```bash
git add app/analyzers/summary_analyzer.py config/prompts/summary.txt tests/analyzers/test_summary_analyzer.py
git commit -m "feat: 实现 AI 摘要生成"
```

---

### Task 6: 实现标签和分类

**Files:**
- Create: `app/analyzers/tag_analyzer.py`
- Create: `app/analyzers/model_selector.py`
- Create: `config/prompts/tags.txt`
- Create: `config/tag_categories.yaml`

**Step 1: 创建标签分析器**

```python
# app/analyzers/tag_analyzer.py
from typing import Any, List
import json
from app.analyzers.base import BaseAnalyzer
from app.analyzers.volcengine.client import VolcengineClient

class TagAnalyzer(BaseAnalyzer):
    def __init__(self, client: VolcengineClient):
        self.client = client

    def analyze(self, entry: Any) -> str:
        existing_tags = entry.tags or "[]"
        existing_tags_list = json.loads(existing_tags) if isinstance(existing_tags, str) else existing_tags

        prompt = """请为以下 GitHub 项目打标签（3-5个）：

项目信息：
标题：{title}
描述：{description}
当前标签：{existing_tags}

要求：
- 标签应该是技术相关的关键词
- 使用英文标签，单词之间用空格分隔
- 标签要具体，避免宽泛的词汇（如 "software"）
- 可以包括：技术栈、应用场景、功能类别等

请只返回标签，不要返回其他内容。
""".format(
            title=entry.title,
            description=entry.description or "",
            existing_tags=", ".join(existing_tags_list)
        )

        response = self.client.chat_completion(
            model="doubao-light",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=100
        )

        new_tags = self._parse_tags(response)
        combined_tags = list(set(existing_tags_list + new_tags))

        return json.dumps(combined_tags)

    def _parse_tags(self, text: str) -> List[str]:
        # 解析 AI 返回的标签
        tags = []
        for line in text.strip().split('\n'):
            line = line.strip()
            if line and not line.startswith('#'):
                # 处理多种标签格式
                if ',' in line:
                    tags.extend([tag.strip() for tag in line.split(',') if tag.strip()])
                elif ' ' in line:
                    tags.extend([tag.strip() for tag in line.split() if tag.strip()])
                else:
                    tags.append(line)

        return [tag.lower() for tag in tags if tag]
```

**Step 2: 创建模型选择器**

```python
# app/analyzers/model_selector.py
from typing import Any

def select_model(entry: Any) -> str:
    """根据内容特征选择合适的模型"""
    if hasattr(entry, 'language') and entry.language and entry.language.lower() != 'english':
        return "skip"

    content_length = len(entry.title + " " + (entry.description or ""))

    if content_length > 1000:
        return "doubao-pro"

    if hasattr(entry, 'stars') and entry.stars and entry.stars > 1000:
        return "doubao-pro"

    return "doubao-light"
```

**Step 3: 创建标签 Prompt**

```text
# config/prompts/tags.txt
请为以下 GitHub 项目打标签（3-5个）：

项目信息：
标题：{title}
描述：{description}
当前标签：{existing_tags}

要求：
- 标签应该是技术相关的关键词
- 使用英文标签，单词之间用空格分隔
- 标签要具体，避免宽泛的词汇（如 "software"）
- 可以包括：技术栈、应用场景、功能类别等

请只返回标签，不要返回其他内容。
```

**Step 4: 创建标签分类配置**

```yaml
# config/tag_categories.yaml
categories:
  - name: "前端开发"
    keywords: ["react", "vue", "javascript", "typescript", "css", "html"]

  - name: "后端开发"
    keywords: ["python", "django", "flask", "nodejs", "express", "go"]

  - name: "人工智能"
    keywords: ["machine-learning", "deep-learning", "ai", "nlp", "computer-vision"]

  - name: "数据科学"
    keywords: ["data-science", "pandas", "numpy", "matplotlib", "data-visualization"]

  - name: "网络安全"
    keywords: ["security", "cryptography", "encryption", "penetration-testing"]

  - name: "区块链"
    keywords: ["blockchain", "cryptocurrency", "bitcoin", "ethereum", "smart-contracts"]
```

**Step 5: 测试标签分析器**

```python
# tests/analyzers/test_tag_analyzer.py
import pytest
from unittest.mock import Mock
from app.analyzers.tag_analyzer import TagAnalyzer

def test_tag_analyzer():
    mock_client = Mock()
    mock_client.chat_completion.return_value = "python data-visualization pandas matplotlib"

    analyzer = TagAnalyzer(mock_client)

    entry = Mock()
    entry.title = "DataVisualizer"
    entry.description = "A Python library for data visualization with pandas and matplotlib"
    entry.tags = '["python"]'
    entry.stars = 1000

    result = analyzer.analyze(entry)

    assert "data-visualization" in result
    assert "pandas" in result
    assert "matplotlib" in result
```

**Step 6: 运行测试**

Run: `pytest tests/analyzers/test_tag_analyzer.py -v`

**Step 7: 提交**

```bash
git add app/analyzers/tag_analyzer.py app/analyzers/model_selector.py config/prompts/tags.txt config/tag_categories.yaml tests/analyzers/test_tag_analyzer.py
git commit -m "feat: 实现标签识别和模型选择"
```

---

## 第三阶段：优化增强

### Task 7: 实现质量评分

**Files:**
- Create: `app/analyzers/score_analyzer.py`
- Create: `app/analyzers/scoring.py`
- Create: `config/prompts/score.txt`

**Step 1: 实现评分系统**

```python
# app/analyzers/scoring.py
from typing import Any, Dict

class ScoringSystem:
    """质量评分系统"""

    @staticmethod
    def calculate_score(analysis: Dict[str, Any]) -> float:
        """计算综合评分（0-100分）"""
        weights = {
            'technical_innovation': 0.3,
            'practical_value': 0.25,
            'project_maturity': 0.2,
            'learning_value': 0.15,
            'maintainability': 0.1
        }

        score = 0
        for factor, weight in weights.items():
            score += analysis.get(factor, 0) * weight

        return round(score, 1)

    @staticmethod
    def rate_technical_innovation(entry: Any) -> int:
        """评估技术创新性（0-100分）"""
        score = 50

        if 'ai' in entry.tags.lower() or 'ml' in entry.tags.lower():
            score += 20
        if entry.stars > 5000:
            score += 15

        return min(score, 100)

    @staticmethod
    def rate_practical_value(entry: Any) -> int:
        """评估实用性（0-100分）"""
        score = 50

        practical_keywords = ['tool', 'library', 'framework', 'utility']
        for keyword in practical_keywords:
            if keyword in entry.title.lower() or keyword in (entry.description or '').lower():
                score += 20

        return min(score, 100)
```

**Step 2: 创建评分分析器**

```python
# app/analyzers/score_analyzer.py
from typing import Any
from app.analyzers.base import BaseAnalyzer
from app.analyzers.volcengine.client import VolcengineClient
from app.analyzers.scoring import ScoringSystem

class ScoreAnalyzer(BaseAnalyzer):
    def __init__(self, client: VolcengineClient):
        self.client = client

    def analyze(self, entry: Any) -> float:
        prompt = """请评估以下 GitHub 项目的质量，按照以下标准评分（0-100分）：

评分维度和权重：
1. 技术创新性（30%）：项目的技术创新程度
2. 实用性（25%）：解决实际问题的价值
3. 项目成熟度（20%）：代码质量、文档、社区活跃程度
4. 学习价值（15%）：对开发者的学习帮助
5. 维护性（10%）：项目可维护性和持续更新

项目信息：
标题：{title}
描述：{description}
标签：{tags}
星标：{stars}

要求：
- 直接返回 0-100 的数字分数
- 不要返回其他内容或解释
""".format(
            title=entry.title,
            description=entry.description or "",
            tags=entry.tags or "[]",
            stars=entry.stars or 0
        )

        response = self.client.chat_completion(
            model="doubao-pro",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=10
        )

        try:
            return float(response.strip())
        except:
            return 50.0
```

**Step 3: 创建评分 Prompt**

```text
# config/prompts/score.txt
请评估以下 GitHub 项目的质量，按照以下标准评分（0-100分）：

评分维度和权重：
1. 技术创新性（30%）：项目的技术创新程度
2. 实用性（25%）：解决实际问题的价值
3. 项目成熟度（20%）：代码质量、文档、社区活跃程度
4. 学习价值（15%）：对开发者的学习帮助
5. 维护性（10%）：项目可维护性和持续更新

项目信息：
标题：{title}
描述：{description}
标签：{tags}
星标：{stars}

要求：
- 直接返回 0-100 的数字分数
- 不要返回其他内容或解释
```

**Step 4: 测试评分系统**

```python
# tests/analyzers/test_score_analyzer.py
import pytest
from unittest.mock import Mock
from app.analyzers.score_analyzer import ScoreAnalyzer
from app.analyzers.scoring import ScoringSystem

def test_scoring_system():
    analysis = {
        'technical_innovation': 80,
        'practical_value': 75,
        'project_maturity': 90,
        'learning_value': 85,
        'maintainability': 70
    }

    score = ScoringSystem.calculate_score(analysis)
    assert score == pytest.approx(82.0)

def test_score_analyzer():
    mock_client = Mock()
    mock_client.chat_completion.return_value = "85"

    analyzer = ScoreAnalyzer(mock_client)

    entry = Mock()
    entry.title = "DataVisualizer"
    entry.description = "A Python library for data visualization"
    entry.tags = ["python", "data", "visualization"]
    entry.stars = 1000

    score = analyzer.analyze(entry)
    assert score == 85.0
```

**Step 5: 运行测试**

Run: `pytest tests/analyzers/test_score_analyzer.py -v`

**Step 6: 提交**

```bash
git add app/analyzers/score_analyzer.py app/analyzers/scoring.py config/prompts/score.txt tests/analyzers/test_score_analyzer.py
git commit -m "feat: 实现质量评分系统"
```

---

## 第四阶段：前端集成

### Task 8: 增强 EntryCard 组件

**Files:**
- Modify: `frontend/src/components/EntryCard.tsx`

**Step 1: 更新 Entry 类型**

```typescript
// frontend/src/types/entry.ts
export interface Entry {
  id: string;
  title: string;
  url: string;
  description?: string;
  language?: string;
  stars?: number;
  tags: string;
  source: string;
  published_at?: string;
  collected_at: string;
  priority: number;
  hash?: string;

  // AI 分析字段
  ai_summary?: string;
  ai_tags: string;
  ai_score?: number;
  ai_category?: string;
  ai_analysis?: string;
  ai_processed_at?: string;
  ai_model_used?: string;
  ai_cost?: number;
}
```

**Step 2: 增强 EntryCard 组件**

```typescript
// frontend/src/components/EntryCard.tsx
import React from 'react';
import { Entry } from '../types/entry';

interface EntryCardProps {
  entry: Entry;
  onAnalyze?: (entryId: string) => void;
  onPriorityChange?: (entryId: string, priority: number) => void;
}

export const EntryCard: React.FC<EntryCardProps> = ({
  entry,
  onAnalyze,
  onPriorityChange
}) => {
  const tags = JSON.parse(entry.tags || '[]');
  const aiTags = entry.ai_tags ? JSON.parse(entry.ai_tags) : [];

  return (
    <div className="bg-white rounded-lg shadow-md p-6 hover:shadow-lg transition-shadow">
      <div className="flex justify-between items-start mb-4">
        <h3 className="text-xl font-semibold text-gray-900">
          <a
            href={entry.url}
            target="_blank"
            rel="noopener noreferrer"
            className="hover:text-blue-600"
          >
            {entry.title}
          </a>
        </h3>
        {entry.ai_score !== undefined && (
          <div className="bg-yellow-100 text-yellow-800 px-3 py-1 rounded-full text-sm font-medium">
            AI: {entry.ai_score}分
          </div>
        )}
      </div>

      {entry.ai_summary && (
        <div className="mb-4 text-gray-600">
          <p className="text-sm">{entry.ai_summary}</p>
        </div>
      )}

      {entry.description && !entry.ai_summary && (
        <div className="mb-4 text-gray-600">
          <p className="text-sm">{entry.description}</p>
        </div>
      )}

      <div className="flex flex-wrap gap-2 mb-4">
        {tags.map((tag: string) => (
          <span
            key={tag}
            className="bg-gray-100 text-gray-800 px-2 py-1 rounded-full text-xs font-medium"
          >
            {tag}
          </span>
        ))}
        {aiTags.map((tag: string) => (
          <span
            key={`ai-${tag}`}
            className="bg-blue-100 text-blue-800 px-2 py-1 rounded-full text-xs font-medium"
          >
            AI: {tag}
          </span>
        ))}
      </div>

      {entry.ai_category && (
        <div className="mb-4">
          <span className="bg-green-100 text-green-800 px-3 py-1 rounded-full text-sm font-medium">
            {entry.ai_category}
          </span>
        </div>
      )}

      <div className="flex justify-between items-center">
        <div className="flex items-center gap-4 text-sm text-gray-500">
          {entry.language && (
            <span className="flex items-center">
              <span className="w-2 h-2 bg-blue-500 rounded-full mr-1"></span>
              {entry.language}
            </span>
          )}
          {entry.stars && (
            <span className="flex items-center">
              <span className="w-2 h-2 bg-yellow-500 rounded-full mr-1"></span>
              {entry.stars} stars
            </span>
          )}
        </div>

        <div className="flex gap-2">
          {onAnalyze && !entry.ai_summary && (
            <button
              onClick={() => onAnalyze(entry.id)}
              className="bg-purple-600 text-white px-3 py-1 rounded-md text-sm font-medium hover:bg-purple-700"
            >
              分析
            </button>
          )}

          <div className="flex gap-1">
            {[1, 2, 3].map((priority) => (
              <button
                key={priority}
                onClick={() => onPriorityChange?.(entry.id, priority)}
                className={`w-8 h-8 rounded-md text-sm font-medium transition-colors ${
                  entry.priority === priority
                    ? 'bg-blue-600 text-white'
                    : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                }`}
              >
                {priority}
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};
```

**Step 3: 更新 API 客户端**

```typescript
// frontend/src/api/client.ts
import axios from 'axios';
import { Entry } from '../types/entry';

const apiClient = axios.create({
  baseURL: 'http://localhost:8800/api',
  timeout: 30000,
});

// 分析条目
export const analyzeEntry = async (entryId: string, model?: string): Promise<Entry> => {
  const response = await apiClient.post(`/analyze/entry/${entryId}`, {
    model: model
  });
  return response.data.data;
};

// 批量分析
export const analyzeBatch = async (entryIds: string[]): Promise<{processed: string[], skipped: string[]}> => {
  const response = await apiClient.post('/analyze/batch', { entryIds });
  return response.data.data;
};

// 获取分析结果
export const getEntryAnalysis = async (entryId: string): Promise<Entry> => {
  const response = await apiClient.get(`/entries/${entryId}/analysis`);
  return response.data.data;
};

// 获取分析统计
export const getAnalysisStats = async (): Promise<any> => {
  const response = await apiClient.get('/analysis/stats');
  return response.data.data;
};

export { apiClient };
```

**Step 4: 提交**

```bash
git add frontend/src/components/EntryCard.tsx frontend/src/types/entry.ts frontend/src/api/client.ts
git commit -m "feat: 增强 EntryCard 组件显示 AI 分析结果"
```

---

### Task 9: 实现筛选和排序功能

**Files:**
- Modify: `frontend/src/components/EntryList.tsx`
- Create: `frontend/src/components/FilterBar.tsx`

**Step 1: 创建筛选栏组件**

```typescript
// frontend/src/components/FilterBar.tsx
import React from 'react';

interface FilterBarProps {
  aiScoreFilter: string;
  aiCategoryFilter: string;
  onScoreFilterChange: (score: string) => void;
  onCategoryFilterChange: (category: string) => void;
}

export const FilterBar: React.FC<FilterBarProps> = ({
  aiScoreFilter,
  aiCategoryFilter,
  onScoreFilterChange,
  onCategoryFilterChange
}) => {
  const categories = [
    '', '前端开发', '后端开发', '人工智能', '数据科学', '网络安全', '区块链'
  ];

  return (
    <div className="bg-white rounded-lg shadow-sm p-4 mb-6">
      <div className="flex flex-wrap gap-4 items-center">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            AI 评分
          </label>
          <select
            value={aiScoreFilter}
            onChange={(e) => onScoreFilterChange(e.target.value)}
            className="p-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
          >
            <option value="">所有评分</option>
            <option value="80+">80分以上</option>
            <option value="70+">70分以上</option>
            <option value="60+">60分以上</option>
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            分类
          </label>
          <select
            value={aiCategoryFilter}
            onChange={(e) => onCategoryFilterChange(e.target.value)}
            className="p-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
          >
            {categories.map(category => (
              <option key={category} value={category}>
                {category || '所有分类'}
              </option>
            ))}
          </select>
        </div>
      </div>
    </div>
  );
};
```

**Step 2: 更新 EntryList 组件**

```typescript
// frontend/src/components/EntryList.tsx
import React, { useState, useEffect } from 'react';
import { Entry } from '../types/entry';
import { EntryCard } from './EntryCard';
import { FilterBar } from './FilterBar';
import { analyzeEntry } from '../api/client';

interface EntryListProps {
  entries: Entry[];
  onPriorityChange?: (entryId: string, priority: number) => void;
}

export const EntryList: React.FC<EntryListProps> = ({ entries, onPriorityChange }) => {
  const [filteredEntries, setFilteredEntries] = useState<Entry[]>(entries);
  const [aiScoreFilter, setAiScoreFilter] = useState<string>('');
  const [aiCategoryFilter, setAiCategoryFilter] = useState<string>('');
  const [analyzingEntryId, setAnalyzingEntryId] = useState<string | null>(null);

  useEffect(() => {
    let filtered = [...entries];

    if (aiScoreFilter) {
      const scoreThreshold = parseInt(aiScoreFilter);
      filtered = filtered.filter(entry =>
        entry.ai_score !== undefined && entry.ai_score >= scoreThreshold
      );
    }

    if (aiCategoryFilter) {
      filtered = filtered.filter(entry =>
        entry.ai_category === aiCategoryFilter
      );
    }

    setFilteredEntries(filtered);
  }, [entries, aiScoreFilter, aiCategoryFilter]);

  const handleAnalyze = async (entryId: string) => {
    setAnalyzingEntryId(entryId);
    try {
      await analyzeEntry(entryId);
      // 刷新条目数据
    } catch (error) {
      console.error('分析失败:', error);
    } finally {
      setAnalyzingEntryId(null);
    }
  };

  return (
    <div>
      <FilterBar
        aiScoreFilter={aiScoreFilter}
        aiCategoryFilter={aiCategoryFilter}
        onScoreFilterChange={setAiScoreFilter}
        onCategoryFilterChange={setAiCategoryFilter}
      />

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {filteredEntries.map(entry => (
          <EntryCard
            key={entry.id}
            entry={entry}
            onAnalyze={handleAnalyze}
            onPriorityChange={onPriorityChange}
          />
        ))}
      </div>

      {filteredEntries.length === 0 && (
        <div className="text-center py-12">
          <p className="text-gray-500">没有找到符合条件的内容</p>
        </div>
      )}
    </div>
  );
};
```

**Step 3: 提交**

```bash
git add frontend/src/components/EntryList.tsx frontend/src/components/FilterBar.tsx
git commit -m "feat: 实现 AI 分析筛选和排序功能"
```

---

## 测试与验证

### Task 10: 集成测试

**Step 1: 运行后端测试**

Run: `pytest tests/analyzers/ -v`

**Step 2: 运行前端测试**

Run: `cd frontend && npm run test`

**Step 3: 启动后端服务**

Run: `uvicorn app.main:app --reload`

**Step 4: 启动前端服务**

Run: `cd frontend && npm run dev`

**Step 5: 测试分析功能**

1. 打开浏览器访问 `http://localhost:5173`
2. 查看已存在的 GitHub 项目
3. 点击"分析"按钮测试 AI 分析功能
4. 验证分析结果显示
5. 测试筛选和排序功能

---

## 部署与监控

### Task 11: 环境配置

**Step 1: 创建环境变量文件**

```bash
# .env
VOLCENGINE_API_KEY=your_api_key
VOLCENGINE_SECRET_KEY=your_secret_key
VOLCENGINE_REGION=cn-north-1
```

**Step 2: 配置 Docker**

```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8800

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8800"]
```

**Step 3: 配置 CI/CD**

```yaml
# .github/workflows/deploy.yml
name: Deploy

on:
  push:
    branches: [ main ]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v4

    - name: Set up Python
      uses: actions/setup-python@v5
      with:
        python-version: '3.11'

    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt

    - name: Run tests
      run: pytest tests/ -v

    - name: Build and deploy
      run: |
        echo "Deploying to production..."
```

**Step 4: 提交**

```bash
git add .env Dockerfile .github/workflows/deploy.yml
git commit -m "feat: 添加部署配置"
```

---

## 总结

**计划完成和保存位置：** `docs/plans/2026-01-22-ai-content-analysis-implementation.md`

### 执行选项

1. **Subagent-Driven（当前会话）** - 我会为每个任务分配新的子代理，任务间进行代码审查，快速迭代
2. **Parallel Session（单独会话）** - 打开新的会话使用 executing-plans 技能，批量执行并设置检查点

**建议：** 对于这个复杂的功能实现，我推荐使用 **Subagent-Driven** 方式，这样可以在每个任务完成后进行代码审查，确保质量和进度控制。

---

**执行命令：** `/subagent-driven-development`

  项目实现总结                                                                                                      
                                                                                                                    
  我已经成功实现了一个 AI 内容分析系统，用于 Content Factory 项目。该系统具有以下功能：                             
                                                                                                                    
  1. AI 内容分析：使用火山引擎的 Doubao 模型对 GitHub 项目内容进行分析                                              
  2. 语言检测：自动检测内容是否为英文，非英文内容会被跳过                                                           
  3. 摘要生成：生成项目的 30 秒摘要，回答核心功能、解决的问题和特色亮点                                             
  4. 标签和分类：自动为项目打标签，并分类到不同的技术领域                                                           
  5. 质量评分：根据技术创新性、实用性、项目成熟度、学习价值和可维护性五个维度进行评分（0-100分）                    
  6. 前端展示：增强了 EntryCard 组件，显示 AI 分析结果，包括摘要、评分、标签和分类                                  
  7. 筛选功能：添加了 AI 评分和分类的筛选功能                                                                       
  8. 预算控制：设置每日预算（10元），防止成本超支                                                                   
                                                                                                                    
  技术架构                                                                                                          
                                                                                                                    
  后端架构：                                                                                                        
  - 使用 Python 3.11+ 和 FastAPI 作为 API 框架                                                                      
  - 使用 SQLModel 作为 ORM                                                                                          
  - 使用 Volcengine SDK 连接到火山引擎 API                                                                          
  - 使用 Alembic 进行数据库迁移                                                                                     
  - 使用 SQLite 作为数据库                                                                                          
                                                                                                                    
  前端架构：                                                                                                        
  - 使用 Vite 作为构建工具                                                                                          
  - 使用 React + TypeScript 作为前端框架                                                                            
  - 使用 Tailwind CSS 进行样式设计                                                                                  
  - 使用 TanStack Query 进行数据管理                                                                                
  - 使用 Axios 进行 HTTP 请求                                                                                       
                                                                                                                    
  实现的功能                                                                                                        
                                                                                                                    
  1. 分析器模块                                                                                                     
                                                                                                                    
  - LanguageDetector：检测内容语言                                                                                  
  - SummaryAnalyzer：生成 30 秒摘要                                                                                 
  - TagAnalyzer：提取标签和分类                                                                                     
  - ScoreAnalyzer：计算质量评分                                                                                     
  - ModelSelector：根据内容复杂度选择合适的模型                                                                     
  - CostCalculator：计算分析成本                                                                                    
                                                                                                                    
  2. API 接口                                                                                                       
                                                                                                                    
  - GET /api/entries：获取条目列表，支持筛选和排序                                                                  
  - POST /api/analyze/entry/{entry_id}：分析单个条目                                                                
  - POST /api/analyze/batch：批量分析条目                                                                           
                                                                                                                    
  3. 前端组件                                                                                                       
                                                                                                                    
  - EntryCard：显示条目信息和 AI 分析结果                                                                           
  - EntryList：显示条目列表，支持筛选和排序                                                                         
  - FilterBar：提供 AI 评分和分类的筛选功能                                                                         
                                                                                                                    
  4. 配置文件                                                                                                       
                                                                                                                    
  - config/ai_config.yaml：AI 分析配置                                                                              
  - config/prompts/summary.txt：摘要生成的 Prompt 模板                                                              
  - config/prompts/tags.txt：标签提取的 Prompt 模板                                                                 
  - config/prompts/score.txt：评分计算的 Prompt 模板                                                                
  - config/tag_categories.yaml：标签分类配置                                                                        
                                                                                                                    
  运行项目                                                                                                          
                                                                                                                    
  1. 启动后端服务器                                                                                                 
                                                                                                                    
  cd "/Users/adrian/Documents/dev/content factory/content source"                                                   
  source .venv/bin/activate                                                                                         
  uvicorn app.api.main:app --port 8800                                                                              
                                                                                                                    
  2. 启动前端开发服务器                                                                                             
                                                                                                                    
  cd "/Users/adrian/Documents/dev/content factory/content source/frontend"                                          
  npm run dev                                                                                                       
                                                                                                                    
  3. 访问应用                                                                                                       
                                                                                                                    
  前端访问地址：http://localhost:5173/                                                                              
  后端 API 地址：http://localhost:8800/                                                                             
                                                                                                                    
  测试                                                                                                              
                                                                                                                    
  项目包含以下测试：                                                                                                
                                                                                                                    
  1. 后端测试：测试分析器模块的功能                                                                                 
  2. 前端测试：测试 EntryCard 和 EntryList 组件的功能                                                               
                                                                                                                    
  运行后端测试：                                                                                                    
  cd "/Users/adrian/Documents/dev/content factory/content source"                                                   
  source .venv/bin/activate                                                                                         
  PYTHONPATH=$(pwd) pytest tests/                                                                                   
                                                                                                                    
  运行前端测试：                                                                                                    
  cd "/Users/adrian/Documents/dev/content factory/content source/frontend"                                          
  npm run test:run                                                                                                  
                                                                                                                    
  注意事项                                                                                                          
                                                                                                                    
  1. 第一次运行项目时，需要运行数据库迁移：                                                                         
  cd "/Users/adrian/Documents/dev/content factory/content source"                                                   
  source .venv/bin/activate                                                                                         
  alembic upgrade head                                                                                              
  2. 需要在 config/ai_config.yaml 中配置火山引擎的 API 密钥。                                                       
  3. 项目设置了每日预算（10元），当每日成本超过预算时，分析功能会停止。                                             
                                                                                                                    
  总结                                                                                                              
                                                                                                                    
  该 AI 内容分析系统为 Content Factory 项目提供了强大的内容分析功能，帮助用户快速理解 GitHub 项目内容、评估质量，并 
  提供智能标签和评分。系统具有良好的架构设计、完整的功能实现和完善的测试套件，确保了系统的稳定性和可维护性。        
                                                                                                                    
✻ Cogitated for 51m 46s           