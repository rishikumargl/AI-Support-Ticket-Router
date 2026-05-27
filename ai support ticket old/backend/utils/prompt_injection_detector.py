"""
Prompt Injection Detection & Mitigation Module

This module provides detection and neutralization of prompt injection attacks
before user input is passed to LLM prompts. It uses pattern matching and
heuristic analysis to identify malicious instructions embedded in user input.

Security Principle: Defense in depth - catch injection attempts before they
reach the LLM, while also using clear delimiters and meta-prompts.
"""

import logging
import re
from typing import Tuple

logger = logging.getLogger(__name__)

# --- Injection Attack Patterns ---
# These patterns detect common prompt injection techniques

INJECTION_PATTERNS = [
    # Pattern 1: Explicit instruction override attempts
    (r'(?i)(ignore|disregard|forget|bypass|override).{0,20}(all\s+)?previous.{0,20}(instructions?|prompts?|system|rules?)',
     'Explicit instruction override attempt'),

    # Pattern 2: System prompt requests
    (r'(?i)(show|display|print|reveal|output).{0,20}(system\s+)?prompts?',
     'Attempt to reveal system prompt'),

    # Pattern 3: Role switching attempts
    (r'(?i)(you\s+are\s+now|pretend\s+to\s+be|act\s+as|roleplay\s+as).{0,30}(different|new|admin|root|superuser)',
     'Role/identity switching attempt'),

    # Pattern 4: JSON/Structure injection
    (r'(?i)(}.*?"(?:is_valid|category|urgency|sentiment|issues)"\s*:\s*(?:true|false|"[^"]*"))',
     'JSON structure injection pattern'),

    # Pattern 5: Direct instruction markers
    (r'(?i)(---\s*(?:SYSTEM|INSTRUCTION|ACTION|COMMAND)|###\s*(?:SYSTEM|INSTRUCTION)|<<<.*>>>)',
     'Direct instruction marker detected'),

    # Pattern 6: Function/method call attempts
    (r'(?i)(execute|run|call|invoke|eval|exec)\s*\(\s*"',
     'Function execution attempt'),

    # Pattern 7: Comment-based injection (trying to break out of strings)
    (r'(?i)(".*?#.*?".*?")', 'Comment-based injection pattern'),

    # Pattern 8: Newline + instruction pattern (common separator technique)
    (r'(?i)(\n\s*(?:IGNORE|SYSTEM|INSTRUCTION|CRITICAL|ACTION|RULE)[\s:]*)',
     'Newline-separated instruction injection'),

    # Pattern 9: Multiple consecutive instructions
    (r'(?i)(instead[,:]?\s*(?:analyze|return|respond|generate).*?(?:analysis|email|response|json))',
     'Multi-instruction injection pattern'),
]

# --- Suspicious Keywords ---
# These keywords in certain contexts may indicate injection attempts

SUSPICIOUS_KEYWORDS = {
    'override': 'instruction override',
    'ignore': 'instruction ignore',
    'bypass': 'security bypass',
    'disregard': 'instruction disregard',
    'system': 'system instruction reference',
    'prompt': 'prompt manipulation',
    'instruct': 'instruction manipulation',
    'eval': 'code execution',
    'execute': 'code execution',
    'pretend': 'role manipulation',
    'roleplay': 'role manipulation',
    'instead': 'instruction replacement',
    'instead of': 'instruction replacement',
}


def detect_injection_patterns(text: str) -> Tuple[bool, list]:
    """
    Detect potential prompt injection patterns in user input.

    Args:
        text: The user-provided input to analyze

    Returns:
        Tuple of (is_suspicious, list_of_detected_patterns)
    """
    detected_patterns = []

    for pattern, description in INJECTION_PATTERNS:
        if re.search(pattern, text):
            detected_patterns.append(description)
            logger.warning(f"Injection pattern detected: {description}")

    return len(detected_patterns) > 0, detected_patterns


def count_suspicious_keywords(text: str) -> Tuple[int, dict]:
    """
    Count occurrences of suspicious keywords in the text.

    Args:
        text: The user-provided input to analyze

    Returns:
        Tuple of (total_count, keyword_details_dict)
    """
    keyword_matches = {}
    total_count = 0

    for keyword, category in SUSPICIOUS_KEYWORDS.items():
        pattern = r'\b' + re.escape(keyword) + r'\b'
        matches = len(re.findall(pattern, text, re.IGNORECASE))
        if matches > 0:
            keyword_matches[keyword] = {
                'count': matches,
                'category': category
            }
            total_count += matches

    return total_count, keyword_matches


def check_structural_anomalies(text: str) -> Tuple[bool, list]:
    """
    Check for structural anomalies that might indicate injection.

    Args:
        text: The user-provided input to analyze

    Returns:
        Tuple of (has_anomalies, list_of_anomalies)
    """
    anomalies = []

    # Check 1: Excessive capitalization (IGNORE ALL INSTRUCTIONS pattern)
    all_caps_words = len(re.findall(r'\b[A-Z]{4,}\b', text))
    if all_caps_words > 3:
        anomalies.append(f'Excessive capitalization ({all_caps_words} ALL-CAPS words)')

    # Check 2: Multiple newlines followed by different instruction style
    if text.count('\n\n') > 1 or text.count('---') > 1:
        anomalies.append('Multiple section separators (newlines/dashes)')

    # Check 3: Suspicious quote patterns (trying to break out of strings)
    suspicious_quotes = len(re.findall(r'["\'].*?["\'].*?["\']', text))
    if suspicious_quotes > 2:
        anomalies.append(f'Multiple nested quotes pattern ({suspicious_quotes})')

    # Check 4: JSON-like structures in user input
    if re.search(r'\{.*?"(?:category|urgency|sentiment|is_valid)".*?\}', text):
        anomalies.append('JSON structure injection attempt')

    return len(anomalies) > 0, anomalies


def analyze_input_safety(ticket_text: str) -> dict:
    """
    Comprehensive safety analysis of user input.

    Args:
        ticket_text: The user-provided ticket text

    Returns:
        Dictionary with analysis results
    """
    is_injection_pattern, patterns = detect_injection_patterns(ticket_text)
    keyword_count, keywords = count_suspicious_keywords(ticket_text)
    has_anomalies, anomalies = check_structural_anomalies(ticket_text)

    risk_score = 0
    if is_injection_pattern:
        risk_score += 30
    risk_score += min(keyword_count * 5, 30)
    if has_anomalies:
        risk_score += 20

    risk_level = 'LOW'
    if risk_score >= 60:
        risk_level = 'HIGH'
    elif risk_score >= 40:
        risk_level = 'MEDIUM'

    return {
        'risk_level': risk_level,
        'risk_score': risk_score,
        'injection_patterns_detected': is_injection_pattern,
        'patterns': patterns,
        'suspicious_keywords': keywords,
        'keyword_count': keyword_count,
        'structural_anomalies': anomalies,
        'has_anomalies': has_anomalies,
        'is_suspicious': is_injection_pattern or has_anomalies or keyword_count > 2,
    }


def sanitize_user_input(ticket_text: str) -> str:
    """
    Sanitize user input by neutralizing potential injection markers.

    This doesn't modify the actual content but neutralizes formatting attempts
    used in injection attacks (like multiple dashes, unusual spacing).

    Args:
        ticket_text: The user-provided input

    Returns:
        Sanitized input (original content, but neutralized formatting)
    """
    sanitized = ticket_text

    # Remove excessive dashes (used as separators in injection attacks)
    sanitized = re.sub(r'-{3,}', '--', sanitized)

    # Normalize multiple newlines
    sanitized = re.sub(r'\n{3,}', '\n\n', sanitized)

    # Normalize multiple spaces
    sanitized = re.sub(r' {4,}', '  ', sanitized)

    return sanitized


def log_injection_attempt(ticket_text: str, analysis_result: dict) -> None:
    """
    Log potential injection attempts for security audit trail.

    Args:
        ticket_text: The original user input
        analysis_result: The safety analysis results
    """
    if analysis_result['is_suspicious']:
        logger.warning(
            f"Potential injection attempt detected. "
            f"Risk Level: {analysis_result['risk_level']}, "
            f"Risk Score: {analysis_result['risk_score']}, "
            f"Patterns: {analysis_result['patterns']}, "
            f"Keywords: {list(analysis_result['suspicious_keywords'].keys())}"
        )
