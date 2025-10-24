import re
from typing import List, Dict, Any

class RegexDetector:
    def detect_sensitive_data(self, text: str) -> List[Dict[str, Any]]:
        findings = []
        
        # Email detection
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        for match in re.finditer(email_pattern, text):
            findings.append({
                'type': 'email',
                'text': match.group(),
                'start_pos': match.start(),
                'end_pos': match.end(),
                'confidence': 0.95,
                'reason': 'Email address detection',
                'suggestion': 'Redact Email'
            })
        
        # Phone detection
        phone_pattern = r'(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'
        for match in re.finditer(phone_pattern, text):
            findings.append({
                'type': 'phone',
                'text': match.group(),
                'start_pos': match.start(),
                'end_pos': match.end(),
                'confidence': 0.85,
                'reason': 'Phone number detection',
                'suggestion': 'Redact Phone'
            })
        
        return sorted(findings, key=lambda x: x['start_pos'])