"""摘要生成分析器测试。"""
import pytest
from unittest.mock import Mock, patch
from app.analyzers.summary_analyzer import SummaryAnalyzer


def test_summary_analyzer():
    """测试摘要生成分析器。"""
    # 创建模拟客户端
    mock_client = Mock()
    mock_client.chat_completion.return_value = "一个用于数据可视化的 Python 库，提供简单易用的 API 和丰富的图表类型。"

    # 创建分析器实例
    analyzer = SummaryAnalyzer(mock_client)

    # 创建模拟条目
    entry = Mock()
    entry.title = "DataVisualizer"
    entry.description = "A Python library for data visualization with simple API and rich chart types"
    entry.tags = ["python", "data", "visualization"]
    entry.stars = 1000

    # 测试分析方法
    result = analyzer.analyze(entry)
    assert len(result) < 100
    assert "数据可视化" in result
    assert "Python" in result or "python" in result
