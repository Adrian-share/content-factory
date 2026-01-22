"""质量评分分析器测试。"""
import pytest
from unittest.mock import Mock
from app.analyzers.score_analyzer import ScoreAnalyzer
from app.analyzers.scoring import ScoringSystem


def test_scoring_system():
    """测试评分系统。"""
    analysis = {
        'technical_innovation': 80,
        'practical_value': 75,
        'project_maturity': 90,
        'learning_value': 85,
        'maintainability': 70
    }

    score = ScoringSystem.calculate_score(analysis)
    assert score == pytest.approx(80.5)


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
