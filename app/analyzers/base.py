from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

class BaseAnalyzer(ABC):
    @abstractmethod
    def analyze(self, entry: Dict[str, Any]) -> Dict[str, Any]:
        pass

    def _validate_entry(self, entry: Dict[str, Any]) -> bool:
        required_fields = ["title", "description", "tags"]
        return all(field in entry and entry[field] for field in required_fields)
