from dataclasses import dataclass
from datetime import datetime
from typing import List, Dict, Any

@dataclass
class RedactionEntry:
    filename: str
    detected_item: str
    item_type: str
    confidence: float
    reason: str
    timestamp: str
    action: str = "redacted"  # redacted, ignored, manual
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "filename": self.filename,
            "detected_item": self.detected_item[:50] + "..." if len(self.detected_item) > 50 else self.detected_item,
            "item_type": self.item_type,
            "confidence": self.confidence,
            "reason": self.reason,
            "timestamp": self.timestamp,
            "action": self.action
        }