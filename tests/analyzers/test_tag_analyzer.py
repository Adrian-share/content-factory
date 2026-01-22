"""标签分析器测试。"""
import pytest
from unittest.mock import Mock
from app.analyzers.tag_analyzer import TagAnalyzer


def test_tag_analyzer():
    """测试标签分析器。"""
    # 创建模拟客户端
    mock_client = Mock()
    mock_client.chat_completion.return_value = "python data-visualization pandas matplotlib"

    # 创建分析器实例
    analyzer = TagAnalyzer(mock_client)

    # 创建模拟条目
    entry = Mock()
    entry.title = "DataVisualizer"
    entry.description = "A Python library for data visualization with pandas and matplotlib"
    entry.tags = '["python"]'
    entry.stars = 1000

    # 测试分析方法
    result = analyzer.analyze(entry)

    assert "data-visualization" in result
    assert "pandas" in result
    assert "matplotlib" in result


def test_tag_classification():
    """测试标签分类功能。"""
    # 创建模拟客户端
    mock_client = Mock()

    # 创建分析器实例
    analyzer = TagAnalyzer(mock_client)

    # 测试前端开发分类
    entry1 = Mock()
    entry1.tags = '["react", "javascript"]'
    assert analyzer.classify(entry1) == "前端开发"

    # 测试后端开发分类
    entry2 = Mock()
    entry2.tags = '["python", "django"]'
    assert analyzer.classify(entry2) == "后端开发"

    # 测试人工智能分类
    entry3 = Mock()
    entry3.tags = '["machine-learning", "nlp"]'
    assert analyzer.classify(entry3) == "人工智能"

    # 测试数据科学分类
    entry4 = Mock()
    entry4.tags = '["pandas", "data-visualization"]'
    assert analyzer.classify(entry4) == "数据科学"

    # 测试其他分类
    entry5 = Mock()
    entry5.tags = '["blockchain"]'
    assert analyzer.classify(entry5) == "区块链"
