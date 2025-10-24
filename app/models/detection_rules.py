import re
from dataclasses import dataclass
from typing import Dict, Pattern

@dataclass
class DetectionRule:
    name: str
    pattern: Pattern
    confidence: float
    description: str

class DetectionRules:
    def __init__(self):
        self.rules = self._initialize_rules()
    
    def _initialize_rules(self) -> Dict[str, DetectionRule]:
        return {
            'email': DetectionRule(
                name='email',
                pattern=re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'),
                confidence=0.95,
                description='Email address detection'
            ),
            'phone': DetectionRule(
                name='phone',
                pattern=re.compile(r'(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'),
                confidence=0.85,
                description='Phone number detection'
            ),
            'credit_card': DetectionRule(
                name='credit_card',
                pattern=re.compile(r'\b\d{4}[- ]?\d{4}[- ]?\d{4}[- ]?\d{4}\b'),
                confidence=0.90,
                description='Credit card number detection'
            ),
            'ssn': DetectionRule(
                name='ssn',
                pattern=re.compile(r'\b\d{3}-\d{2}-\d{4}\b'),
                confidence=0.98,
                description='Social Security Number detection'
            ),
            'name': DetectionRule(
                name='name',
                pattern=re.compile(r'\b(?:Mr\.|Ms\.|Mrs\.|Dr\.)\s+[A-Z][a-z]+\s+[A-Z][a-z]+\b', re.IGNORECASE),
                confidence=0.65,
                description='Name with title detection'
            )
        }
    
    def get_all_rules(self):
        return self.rules