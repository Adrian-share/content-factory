"""语言检测模块测试。"""
import pytest
from app.analyzers.language_detector import is_english_content


def test_english_content():
    """测试英文内容检测"""
    assert is_english_content("A Python library for data analysis") == True
    assert is_english_content("一个数据分析的 Python 库") == False
    assert is_english_content("这是中文内容") == False
    assert is_english_content("12345 纯数字内容") == False
