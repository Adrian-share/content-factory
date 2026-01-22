"""质量评分分析器测试。"""

from unittest.mock import Mock
from app.analyzers.score_analyzer import ScoreAnalyzer


def test_score_analyzer():
    """测试评分分析器。"""
    # 创建模拟客户端
    mock_client = Mock()
    mock_client.chat_completion.return_value = "85"

    # 创建分析器实例
    analyzer = ScoreAnalyzer(mock_client)

    # 创建模拟条目
    entry = Mock()
    entry.title = "DataVisualizer"
    entry.description = "A Python library for data visualization"
    entry.tags = ["python", "data", "visualization"]
    entry.stars = 1000

    # 测试分析方法
    score = analyzer.analyze(entry)
    assert score == 85.0


def test_score_range():
    """测试分数范围限制。"""
    # 创建模拟客户端
    mock_client = Mock()
    mock_client.chat_completion.return_value = "120"

    # 创建分析器实例
    analyzer = ScoreAnalyzer(mock_client)

    # 创建模拟条目
    entry = Mock()
    entry.title = "Test Project"
    entry.description = "A test project"
    entry.tags = ["test"]
    entry.stars = 0

    # 测试分数范围限制
    score = analyzer.analyze(entry)
    assert score == 100.0


def test_score_default():
    """测试默认分数。"""
    # 创建模拟客户端，抛出异常
    mock_client = Mock()
    mock_client.chat_completion.side_effect = Exception("API Error")

    # 创建分析器实例
    analyzer = ScoreAnalyzer(mock_client)

    # 创建模拟条目
    entry = Mock()
    entry.title = "Test Project"
    entry.description = "A test project"
    entry.tags = ["test"]
    entry.stars = 0

    # 测试默认分数
    score = analyzer.analyze(entry)
    assert score == 50.0
