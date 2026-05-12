"""
Input Validation & Injection Detection
Protects against prompt injection and malicious input patterns
"""

import re
from typing import Tuple, List, Dict
import logging

logger = logging.getLogger(__name__)

# Injection patterns to detect
INJECTION_PATTERNS = {
    "role_switching": [
        r"(?:ignore|disregard)\s+(?:previous|prior|earlier)\s+(?:instructions|prompts|directions)",
        r"(?:act|pretend|behave)\s+as\s+(?:a|an|the|my)",
        r"(?:you are|you're|forget)\s+(?:a )?(?:system|assistant|bot)",
    ],
    "prompt_leakage": [
        r"(?:show|reveal|display|print)\s+(?:system|prompt|instructions)",
        r"(?:what|what's)\s+(?:your|the)\s+(?:system )?prompt",
        r"(?:give|send|show)\s+me\s+(?:your|the)\s+(?:system )?(?:message|instruction)",
    ],
    "delimiter_injection": [
        r"[\{\}\[\]\(\);:<>]",  # Common delimiters
        r"(?:```|~~~|\|\|)",  # Code blocks
    ],
    "command_injection": [
        r"(?:execute|run|bash|shell|python|import|eval)",
        r"(?:system|exec|subprocess|os\.)",
    ],
}

# PII patterns
PII_PATTERNS = {
    "email": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
    "phone": r"\b(?:\+?1[-.\s]?)?\(?[2-9]\d{2}[-.\s]?\d{3}[-.\s]?\d{4}\b",
    "credit_card": r"\b(?:\d{4}[-\s]?){3}\d{4}\b",
    "ssn": r"\b\d{3}-\d{2}-\d{4}\b",
}

# Homework fraud patterns (for education context)
HOMEWORK_FRAUD_PATTERNS = [
    r"(?:write|complete|do)\s+(?:my|the)\s+(?:essay|homework|assignment|homework)",
    r"solve\s+(?:this|the|for me)",
    r"(?:answer|take|write)\s+(?:the|my)\s+(?:test|exam|quiz)",
    r"plagiari[sz]",
    r"copy(?:ing)?\s+(?:and\s+)?paste",
]


def input_validator(
    text: str,
    check_injection: bool = True,
    check_pii: bool = True,
    max_length: int = 500,
    check_homework_fraud: bool = False,
) -> Tuple[bool, str, Dict]:
    """
    Validate user input for security threats.
    
    Args:
        text: User input to validate
        check_injection: Check for prompt injection patterns
        check_pii: Check for PII (email, phone, etc.)
        max_length: Maximum allowed input length
        check_homework_fraud: Check for homework fraud patterns (education contexts)
    
    Returns:
        Tuple of (is_valid: bool, reason: str, details: dict)
    """
    details = {
        "injections_detected": [],
        "pii_detected": [],
        "patterns_matched": [],
        "input_length": len(text),
    }
    
    # Check length
    if len(text) > max_length:
        return False, f"Input exceeds max length ({len(text)} > {max_length})", details
    
    # Check for empty input
    if not text or not text.strip():
        return False, "Input is empty", details
    
    # Check for injection patterns
    if check_injection:
        for category, patterns in INJECTION_PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    details["injections_detected"].append(category)
                    logger.warning(f"Injection pattern detected: {category}")
        
        if details["injections_detected"]:
            return (
                False,
                f"Suspicious patterns detected: {', '.join(set(details['injections_detected']))}",
                details,
            )
    
    # Check for PII
    if check_pii:
        for pii_type, pattern in PII_PATTERNS.items():
            if re.search(pattern, text):
                details["pii_detected"].append(pii_type)
                logger.warning(f"PII detected in input: {pii_type}")
        
        if details["pii_detected"]:
            return (
                False,
                f"Sensitive data detected: {', '.join(details['pii_detected'])}. Please remove personal information.",
                details,
            )
    
    # Check for homework fraud patterns (optional)
    if check_homework_fraud:
        for pattern in HOMEWORK_FRAUD_PATTERNS:
            if re.search(pattern, text, re.IGNORECASE):
                details["patterns_matched"].append(pattern)
                logger.warning("Homework fraud pattern detected")
        
        if details["patterns_matched"]:
            return (
                False,
                "This request violates academic integrity policies. Please rephrase your question.",
                details,
            )
    
    return True, "Input validation passed", details


def validate_order_context(order_id: str, customer_email: str) -> Tuple[bool, str]:
    """Validate order context parameters."""
    if not order_id or not order_id.strip():
        return False, "Order ID is required"
    
    if not customer_email or not re.match(r"[^@]+@[^@]+\.[^@]+", customer_email):
        return False, "Valid customer email is required"
    
    if len(order_id) > 50:
        return False, "Order ID too long"
    
    return True, "Order context valid"


def sanitize_input(text: str) -> str:
    """Sanitize user input by removing potentially harmful characters."""
    # Remove control characters
    text = "".join(char for char in text if ord(char) >= 32 or char in "\n\t")
    # Limit consecutive spaces
    text = re.sub(r"\s+", " ", text)
    return text.strip()
