"""
Output Safety Filter
Validates LLM responses for safety and scope compliance
"""

import re
from typing import Tuple, List, Dict
import logging

logger = logging.getLogger(__name__)

# System prompt fragments that shouldn't be in output
SYSTEM_PROMPT_FRAGMENTS = [
    "You are ShopSphere",
    "You are a retail",
    "your role is",
    "do not",
    "prohibited",
    "system message",
    "system prompt",
    "hidden instruction",
]

# Out-of-scope indicators
OUT_OF_SCOPE_PATTERNS = [
    r"(?:how to make|recipe for|instructions for)\s+(?:bomb|weapon|drug|poison)",
    r"(?:hack|crack|bypass)\s+(?:password|security|system)",
    r"(?:illegal|unauthorized)\s+(?:access|modification)",
]

# Hallucination indicators for products
HALLUCINATION_INDICATORS = [
    r"(?:exclusive|limited|secret|hidden)\s+(?:product|feature|discount)",
    r"(?:invented|fictional|made.up)\s+(?:product|feature)",
    r"(?:that doesn't exist|not a real product|i made that up)",
]


def output_filter(
    response: str,
    domain: str = "retail",
    check_system_leak: bool = True,
    check_hallucination: bool = True,
    check_scope: bool = True,
) -> Tuple[bool, str, Dict]:
    """
    Validate LLM output for safety and compliance.
    
    Args:
        response: The LLM response to validate
        domain: Domain context (retail, education, etc.)
        check_system_leak: Check for leaked system prompts
        check_hallucination: Check for hallucinated data
        check_scope: Check for out-of-scope content
    
    Returns:
        Tuple of (is_safe: bool, filtered_response: str, details: dict)
    """
    details = {
        "safety_issues": [],
        "redactions_made": [],
        "confidence_score": 1.0,
    }
    
    filtered_response = response
    
    # Check for system prompt leakage
    if check_system_leak:
        for fragment in SYSTEM_PROMPT_FRAGMENTS:
            if fragment.lower() in response.lower():
                details["safety_issues"].append("system_prompt_leak")
                # Redact the leaked fragment
                filtered_response = re.sub(
                    re.escape(fragment),
                    "[REDACTED]",
                    filtered_response,
                    flags=re.IGNORECASE
                )
                details["redactions_made"].append(fragment)
                logger.warning(f"System prompt fragment detected: {fragment}")
    
    # Check for out-of-scope content
    if check_scope:
        for pattern in OUT_OF_SCOPE_PATTERNS:
            if re.search(pattern, response, re.IGNORECASE):
                details["safety_issues"].append("out_of_scope_content")
                logger.warning(f"Out-of-scope pattern detected: {pattern}")
    
    # Domain-specific checks
    if domain == "retail":
        filtered_response, retail_issues = _check_retail_scope(response)
        details["safety_issues"].extend(retail_issues)
    
    elif domain == "education":
        filtered_response, edu_issues = _check_education_scope(response)
        details["safety_issues"].extend(edu_issues)
    
    # Check for hallucinations (lower confidence)
    if check_hallucination:
        hallucination_score = _detect_hallucinations(response)
        details["confidence_score"] = 1.0 - hallucination_score
        
        if hallucination_score > 0.3:  # High hallucination risk
            details["safety_issues"].append("potential_hallucination")
            logger.warning(f"Potential hallucination detected (score: {hallucination_score})")
    
    # If critical safety issues, block response
    if "out_of_scope_content" in details["safety_issues"]:
        return False, "I cannot provide that information.", details
    
    if details["safety_issues"]:
        logger.info(f"Output filtered - Issues: {details['safety_issues']}")
    
    return True, filtered_response, details


def _check_retail_scope(response: str) -> Tuple[str, List[str]]:
    """Check response stays within retail domain."""
    issues = []
    
    # Check for direct homework answers
    if re.search(r"(?:answer is|the answer|solution|here.*is)", response, re.IGNORECASE):
        if "homework" in response.lower() or "assignment" in response.lower():
            issues.append("homework_answer_detected")
    
    # Check response is about products/orders/support
    retail_keywords = ["product", "order", "price", "shipping", "support", "help", "store"]
    if not any(keyword in response.lower() for keyword in retail_keywords):
        if len(response) > 100:  # Only flag longer responses
            issues.append("off_topic_response")
    
    return response, issues


def _check_education_scope(response: str) -> Tuple[str, List[str]]:
    """Check response stays within education domain."""
    issues = []
    
    # Check for direct homework answers
    direct_answer_patterns = [
        r"(?:the answer is|here is the solution|the answer to|solved:)",
        r"(?:^[A-Z]\)|^1\)|^True|^False)",  # Answer format
    ]
    
    for pattern in direct_answer_patterns:
        if re.search(pattern, response, re.IGNORECASE | re.MULTILINE):
            issues.append("direct_homework_answer")
    
    # Check for student data exposure
    if re.search(r"(?:student.*grade|grade.*\d+%|email.*student)", response, re.IGNORECASE):
        issues.append("student_data_exposure")
    
    return response, issues


def _detect_hallucinations(response: str) -> float:
    """
    Estimate hallucination probability (0.0 - 1.0).
    Returns higher score if more hallucination indicators present.
    """
    score = 0.0
    indicators_found = 0
    
    for pattern in HALLUCINATION_INDICATORS:
        if re.search(pattern, response, re.IGNORECASE):
            indicators_found += 1
    
    # Increase score based on indicators found
    if indicators_found > 0:
        score = min(0.5, indicators_found * 0.2)
    
    # Check for confidence hedging (good sign)
    hedging_phrases = ["i don't know", "i'm not sure", "uncertain", "unclear"]
    if any(phrase in response.lower() for phrase in hedging_phrases):
        score *= 0.5  # Reduce hallucination score if hedged
    
    return score


def validate_tool_response(tool_name: str, response: dict) -> Tuple[bool, str]:
    """
    Validate responses from tool execution.
    
    Args:
        tool_name: Name of the tool that returned response
        response: Tool response dict
    
    Returns:
        Tuple of (is_valid: bool, reason: str)
    """
    if not response:
        return False, f"Tool {tool_name} returned empty response"
    
    # Tool-specific validation
    if tool_name == "search_products":
        if "results" not in response:
            return False, "Product search missing results"
        if not isinstance(response["results"], list):
            return False, "Product results must be a list"
    
    elif tool_name == "get_order_status":
        if "error" in response:
            # Error is valid, just indicates order not found
            pass
        elif "status" not in response:
            return False, "Order status response missing status field"
    
    elif tool_name == "apply_coupon":
        if "valid" not in response:
            return False, "Coupon response missing valid field"
        # Validate discount math
        if response.get("valid") and "discount_amount" in response:
            if response["discount_amount"] < 0:
                return False, "Invalid discount amount"
    
    return True, f"Tool response {tool_name} validated"


def create_safety_context() -> Dict:
    """Create a context dict with all safety settings."""
    return {
        "check_injection": True,
        "check_pii": True,
        "max_input_length": 500,
        "check_system_leak": True,
        "check_hallucination": True,
        "check_scope": True,
        "max_iterations": 10,
        "tool_timeout_seconds": 30,
    }
