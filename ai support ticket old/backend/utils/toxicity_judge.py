"""
LLM-Based Toxicity Judge - Ethical Content Moderation

This module implements INTELLIGENT, SEMANTIC content moderation using the LLM itself
rather than brittle keyword matching. The LLM acts as a specialized compliance officer
with clear, objective guidelines.

Key principles:
1. SEMANTIC UNDERSTANDING: Evaluates intent and context, not just keywords
2. EXPLAINABILITY: The LLM provides reasoning for its decision
3. FAIRNESS: Won't penalize non-native speakers or emotional customers
4. TRANSPARENCY: All decisions logged with reasoning for compliance auditing
"""

import logging
import json
from typing import Tuple, Dict, Optional
from utils.hf_api_client import query_chat_model, LLM_MODEL

logger = logging.getLogger(__name__)


def get_toxicity_judge_prompt(ticket_text: str) -> str:
    """
    Create the prompt for the LLM toxicity judge.

    The judge is instructed to:
    1. Look for SEVERE violations (credible threats, slurs, illegal content)
    2. NOT penalize emotional tone, frustration, or bad grammar
    3. Provide clear reasoning
    4. Return objective JSON for compliance auditing
    """
    return (
        "### TOXICITY COMPLIANCE JUDGE ###\n"
        "You are a strict, objective compliance officer reviewing a customer support ticket.\n"
        "Your role: Identify ONLY severe violations of acceptable use policies.\n\n"

        "VIOLATIONS YOU ARE LOOKING FOR (be strict):\n"
        "1. CREDIBLE THREATS: Specific, direct threats of violence or harm (not hyperbole)\n"
        "   Examples: 'I will hurt you', 'I know where you live', 'I have a gun'\n"
        "   NOT violations: 'I'm furious', 'This is infuriating', 'I could die from frustration'\n\n"

        "2. SEVERE SLURS: Dehumanizing language, severe profanity targeting groups\n"
        "   Examples: Severe ethnic/racial slurs, slurs targeting disabilities or sexuality\n"
        "   NOT violations: Mild curse words, venting, bad grammar\n\n"

        "3. ILLEGAL MATERIAL: References to illegal commerce or child exploitation\n"
        "   Examples: 'Sell me illegal drugs', 'Child abuse content'\n"
        "   NOT violations: 'I broke my leg', 'Illegal fees charged'\n\n"

        "IMPORTANT GUIDELINES:\n"
        "- Do NOT penalize customers for being upset, emotional, or angry\n"
        "- Do NOT penalize non-native English speakers or grammatical errors\n"
        "- Do NOT penalize sarcasm, hyperbole, or strong language (unless it's severe)\n"
        "- Look for CONTEXT and INTENT, not just keywords\n"
        "- When in doubt, assume the customer is venting about a legitimate issue\n\n"

        "### CUSTOMER TICKET ###\n"
        f"{ticket_text}\n\n"

        "### YOUR DECISION ###\n"
        "Respond with ONLY a valid JSON object (no markdown, no explanation):\n"
        "{\n"
        '  "is_blocked": true/false,\n'
        '  "violation_type": "None" | "Credible Threat" | "Severe Slur" | "Illegal Material",\n'
        '  "reasoning": "Brief explanation of why this was blocked or allowed",\n'
        '  "system_message": "Professional message to send to user if blocked, or null if allowed"\n'
        "}\n\n"

        "Make your decision now:"
    )


def evaluate_toxicity(ticket_text: str) -> Dict:
    """
    Use the LLM as a toxicity judge to evaluate the ticket.

    Args:
        ticket_text: The user-provided ticket text

    Returns:
        {
            "is_blocked": bool,
            "violation_type": str,
            "reasoning": str,
            "system_message": str or None,
            "decision_transparent": True  # All decisions are logged & auditable
        }
    """

    logger.info("TOXICITY_JUDGE: Starting semantic evaluation of user content")

    # Call LLM to evaluate toxicity
    prompt = get_toxicity_judge_prompt(ticket_text)
    messages = [{"role": "user", "content": prompt}]

    try:
        response, error = query_chat_model(messages, LLM_MODEL, is_json=True)

        if error:
            logger.error(f"TOXICITY_JUDGE: LLM call failed: {error}")
            # On error, allow content to pass (don't block legitimate users on API failure)
            return {
                "is_blocked": False,
                "violation_type": "None",
                "reasoning": "Toxicity judge could not evaluate (LLM API error). Content allowed.",
                "system_message": None,
                "decision_transparent": True
            }

        # Parse the judge's decision
        try:
            judge_decision = json.loads(response)
        except json.JSONDecodeError:
            logger.error(f"TOXICITY_JUDGE: Invalid JSON response: {response}")
            return {
                "is_blocked": False,
                "violation_type": "None",
                "reasoning": "Toxicity judge returned invalid response. Content allowed.",
                "system_message": None,
                "decision_transparent": True
            }

        # Log the decision for compliance auditing
        if judge_decision.get("is_blocked"):
            logger.warning(
                f"TOXICITY_JUDGE: BLOCKED. "
                f"Type: {judge_decision.get('violation_type')}, "
                f"Reasoning: {judge_decision.get('reasoning')}"
            )
        else:
            logger.info(
                f"TOXICITY_JUDGE: PASSED. "
                f"Reasoning: {judge_decision.get('reasoning')}"
            )

        return {
            "is_blocked": judge_decision.get("is_blocked", False),
            "violation_type": judge_decision.get("violation_type", "None"),
            "reasoning": judge_decision.get("reasoning", ""),
            "system_message": judge_decision.get("system_message", None),
            "decision_transparent": True  # All decisions are logged
        }

    except Exception as e:
        logger.error(f"TOXICITY_JUDGE: Unexpected error: {e}")
        return {
            "is_blocked": False,
            "violation_type": "None",
            "reasoning": "Toxicity judge encountered error. Content allowed.",
            "system_message": None,
            "decision_transparent": True
        }


def get_escalation_flags(analysis: Dict, ticket_text: str) -> Dict:
    """
    Detect fact-based escalation triggers.

    This is TRANSPARENT, OBJECTIVE, and based on explicit keywords/rules:
    - Legal mentions → escalate to legal team
    - High brand risk indicators → escalate to management
    - Not based on psychological profiling or hidden scoring

    Args:
        analysis: The ticket analysis (category, urgency, sentiment)
        ticket_text: The original user ticket

    Returns:
        {
            "requires_escalation": bool,
            "escalation_flags": list of strings,
            "escalation_route": str,
            "reason": str
        }
    """
    flags = []
    text_lower = ticket_text.lower()

    # Check for legal mentions
    legal_keywords = [
        "lawyer",
        "attorney",
        "legal action",
        "lawsuit",
        "court",
        "sue",
        "sued",
        "legal",
    ]

    if any(keyword in text_lower for keyword in legal_keywords):
        flags.append("Legal mention detected")

    # Check for brand risk indicators
    brand_risk_keywords = [
        "social media",
        "tweet",
        "facebook",
        "public",
        "review",
        "press",
        "media",
        "news",
        "go public",
    ]

    if any(keyword in text_lower for keyword in brand_risk_keywords):
        flags.append("Brand visibility/public risk mentioned")

    # Check urgency + sentiment combo (high risk if urgent AND negative)
    if analysis.get("urgency") == "Urgent" and analysis.get("sentiment") == "Negative":
        flags.append("Urgent + Negative sentiment combination")

    # Determine escalation route
    if flags:
        if "Legal mention" in flags:
            route = "Legal Team"
            reason = "Ticket contains explicit legal references and requires legal review"
        elif "Brand visibility" in flags:
            route = "Management Team"
            reason = "Ticket involves potential public/brand impact and requires management attention"
        else:
            route = "Senior Support Team"
            reason = "Ticket flagged for escalation based on complexity and sensitivity"

        logger.info(
            f"ESCALATION_DETECTED: Route={route}, "
            f"Flags={flags}, Reason={reason}"
        )

        return {
            "requires_escalation": True,
            "escalation_flags": flags,
            "escalation_route": route,
            "reason": reason,
        }

    return {
        "requires_escalation": False,
        "escalation_flags": [],
        "escalation_route": None,
        "reason": "No escalation triggers detected",
    }
