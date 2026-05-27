"""
Ticket Processing Service

This service contains the core business logic for orchestrating the AI workflow
for a support ticket. It uses utility functions and prompt templates to perform
its tasks, with integrated AI safety guardrails for prompt injection detection.
"""
import logging
import json
import time
from utils.hf_api_client import query_chat_model, LLM_MODEL
from utils.prompt_injection_detector import analyze_input_safety, log_injection_attempt
from utils.toxicity_judge import evaluate_toxicity, get_escalation_flags
from services.analytics_service import analytics
from prompts import prompt_templates

MAX_RETRIES = 2

def validate_analysis(ticket_text, analysis):
    """Judge 1: Validate ticket analysis."""
    prompt = prompt_templates.get_validate_analysis_prompt(ticket_text, analysis)
    messages = [{"role": "user", "content": prompt}]
    response, error = query_chat_model(messages, LLM_MODEL, is_json=True)
    if error:
        return None, error
    try:
        validation = json.loads(response)
        return validation, None
    except json.JSONDecodeError:
        logging.error(f"Judge 1 (Analysis Validation) returned invalid JSON: {response}")
        return None, {"error": "Judge 1 validation failed: LLM returned non-JSON response. This is a critical validation stage."}

def validate_steps(ticket_text, steps, category):
    """Judge 2: Validate troubleshooting steps."""
    prompt = prompt_templates.get_validate_steps_prompt(ticket_text, steps, category)
    messages = [{"role": "user", "content": prompt}]
    response, error = query_chat_model(messages, LLM_MODEL, is_json=True)
    if error:
        return None, error
    try:
        validation = json.loads(response)
        return validation, None
    except json.JSONDecodeError:
        logging.error(f"Judge 2 (Steps Validation) returned invalid JSON: {response}")
        return None, {"error": "Judge 2 validation failed: LLM returned non-JSON response. This is a critical validation stage."}

def process_support_ticket(ticket_text):
    """
    Orchestrates the full pipeline:
    0. TOXICITY CHECK: LLM-based content moderation (TRANSPARENT, SEMANTIC, FAIR)
    1. PROMPT INJECTION: Detect potential injection attempts
    2. LLM Call 1: Analyze Support Ticket
    3. Judge 1: Validate analysis (with retries)
    4. LLM Call 2: Generate troubleshooting steps
    5. Judge 2: Validate steps (with retries)
    6. LLM Call 3: Generate final email
    7. ESCALATION: Check for legal/brand risk flags
    8. Return complete result

    Returns:
        Tuple of (result_dict, error_dict or None)
    """
    start_time = time.time()

    # === STEP 0: TOXICITY JUDGE - Ethical Content Moderation ===
    # This uses the LLM intelligently to evaluate semantic intent, not keyword matching
    logging.info("Step 0/8: TOXICITY CHECK - Evaluating content against ethical guidelines...")
    try:
        toxicity_result = evaluate_toxicity(ticket_text)

        if toxicity_result["is_blocked"]:
            logging.warning(
                f"TOXICITY_JUDGE: Content blocked. "
                f"Type: {toxicity_result['violation_type']}, "
                f"Reasoning: {toxicity_result['reasoning']}"
            )
            # Return error immediately - do not proceed with downstream processing
            return None, {
                "error": "Content Policy Violation",
                "violation_type": toxicity_result["violation_type"],
                "system_message": toxicity_result["system_message"],
                "status_code": 400,
                "is_content_block": True
            }

        logging.info(
            f"TOXICITY_JUDGE: Content passed. "
            f"Reasoning: {toxicity_result['reasoning']}"
        )

    except Exception as e:
        logging.error(f"TOXICITY_JUDGE: Error during evaluation: {e}")
        # On error, continue (don't block legitimate users on judge failure)
        pass

    # === STEP 1: PROMPT INJECTION DETECTION ===
    logging.info("Step 1/8: Running prompt injection safety checks...")
    safety_analysis = analyze_input_safety(ticket_text)

    if safety_analysis['is_suspicious']:
        log_injection_attempt(ticket_text, safety_analysis)
        logging.warning(
            f"Suspicious input detected (Risk: {safety_analysis['risk_level']}, Score: {safety_analysis['risk_score']}). "
            f"Patterns: {safety_analysis['patterns']}. Processing continues with hardened prompts."
        )

    # === STEP 1: LLM Call 1 - Analyze Support Ticket ===
    logging.info("Step 1/7: Analyzing ticket...")
    analysis_prompt = prompt_templates.get_analysis_prompt(ticket_text)
    analysis_messages = [{"role": "user", "content": analysis_prompt}]
    analysis_json_str, error = query_chat_model(analysis_messages, LLM_MODEL, is_json=True)
    if error:
        analytics.record_error("LLM Call 1 (Analysis) failed", ticket_text)
        return None, error
    try:
        analysis = json.loads(analysis_json_str)
    except json.JSONDecodeError:
        logging.error(f"Failed to parse JSON from analysis model: {analysis_json_str}")
        analytics.record_error("JSON parsing failed in analysis step", ticket_text)
        return None, {"error": "Failed to get a valid analysis from the AI model."}
    logging.info(f"Analysis complete: {analysis}")

    # === STEP 2: Judge 1 - Validate Analysis ===
    logging.info("Step 2/7: Validating analysis...")
    for attempt in range(MAX_RETRIES + 1):
        validation, error = validate_analysis(ticket_text, analysis)
        if error:
            return None, error
        if validation.get("is_valid", True):
            logging.info("Analysis validation passed.")
            break
        else:
            logging.warning(f"Analysis validation failed (attempt {attempt + 1}/{MAX_RETRIES + 1}): {validation.get('issues')}")
            if attempt < MAX_RETRIES:
                logging.info("Retrying analysis generation...")
                analysis_json_str, error = query_chat_model(analysis_messages, LLM_MODEL, is_json=True)
                if error:
                    return None, error
                try:
                    analysis = json.loads(analysis_json_str)
                except json.JSONDecodeError:
                    return None, {"error": "Failed to regenerate valid analysis."}
            else:
                logging.warning("Max retries exceeded for analysis validation. Proceeding with current analysis.")

    # === STEP 3: LLM Call 2 - Conditional Guidance Generation ===
    logging.info("Step 3/7: Generating troubleshooting steps...")
    if analysis['urgency'] == 'Urgent':
        guidance_prompt = prompt_templates.get_urgent_guidance_prompt(ticket_text, analysis['category'])
        guidance_type = "Urgent Troubleshooting Steps"
    else:
        guidance_prompt = prompt_templates.get_self_service_guidance_prompt(ticket_text, analysis['category'])
        guidance_type = "Detailed Self-Service Guidance"

    guidance_messages = [{"role": "user", "content": guidance_prompt}]
    agent_guidance, error = query_chat_model(guidance_messages, LLM_MODEL)
    if error:
        return None, error
    logging.info("Guidance generated.")

    # === STEP 4: Judge 2 - Validate Steps ===
    logging.info("Step 4/7: Validating troubleshooting steps...")
    for attempt in range(MAX_RETRIES + 1):
        validation, error = validate_steps(ticket_text, agent_guidance, analysis['category'])
        if error:
            return None, error
        if validation.get("is_valid", True):
            logging.info("Steps validation passed.")
            break
        else:
            logging.warning(f"Steps validation failed (attempt {attempt + 1}/{MAX_RETRIES + 1}): {validation.get('issues')}")
            if attempt < MAX_RETRIES:
                logging.info("Retrying steps generation...")
                agent_guidance, error = query_chat_model(guidance_messages, LLM_MODEL)
                if error:
                    return None, error
            else:
                logging.warning("Max retries exceeded for steps validation. Proceeding with current steps.")

    # === Routing Decision ===
    urgency = analysis.get('urgency')
    sentiment = analysis.get('sentiment')
    category = analysis.get('category')
    if urgency == 'Urgent' or sentiment == 'Negative':
        routing_decision = "Priority Support Team"
    elif category == 'Technical Problem':
        routing_decision = "Technical Support"
    elif category == 'Billing Issue':
        routing_decision = "Billing Department"
    elif category == 'General Inquiry':
        routing_decision = "Default Queue"
    else:
        routing_decision = "Default Queue"

    # === STEP 5: LLM Call 3 - Generate Final Email ===
    logging.info("Step 5/7: Generating customer email...")
    email_prompt = prompt_templates.get_email_generation_prompt(ticket_text, analysis, routing_decision)
    email_messages = [{"role": "user", "content": email_prompt}]
    customer_email_preview, error = query_chat_model(email_messages, LLM_MODEL)
    if error:
        return None, error
    logging.info("Customer email preview generated.")

    # === STEP 6: Fact-Based Escalation Detection ===
    logging.info("Step 6/8: Checking for escalation triggers (legal/brand risk)...")
    escalation_info = get_escalation_flags(analysis, ticket_text)

    if escalation_info["requires_escalation"]:
        logging.warning(
            f"ESCALATION_TRIGGERED: Route={escalation_info['escalation_route']}, "
            f"Flags={escalation_info['escalation_flags']}, "
            f"Reason={escalation_info['reason']}"
        )
        # Override routing decision with escalation route
        routing_decision = escalation_info['escalation_route']

    # === STEP 7: Final Response Assembly ===
    logging.info("Step 7/8: Assembling final response...")
    response_data = {
        "analysis": analysis,
        "routing": {
            "decision": routing_decision,
            "escalation_required": escalation_info["requires_escalation"],
            "escalation_flags": escalation_info["escalation_flags"],
            "escalation_reason": escalation_info.get("reason", None)
        },
        "agent_guidance": {"type": guidance_type, "guidance": agent_guidance},
        "customer_response": {"email_preview": customer_email_preview}
    }

    # === STEP 8: Record Analytics ===
    processing_time = time.time() - start_time
    analytics.record_ticket(analysis, routing_decision, processing_time)
    logging.info(f"Pipeline completed successfully in {processing_time:.2f}s. Analytics recorded.")

    return response_data, None