"""
Ticket Processing Service

This service contains the core business logic for orchestrating the AI workflow
for a support ticket. It uses utility functions and prompt templates to perform
its tasks.
"""
import logging
import json
from utils.hf_api_client import query_chat_model, LLM_MODEL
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
        logging.warning(f"Failed to parse validation response: {response}")
        return {"is_valid": True}, None  # Default to valid if parsing fails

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
        logging.warning(f"Failed to parse validation response: {response}")
        return {"is_valid": True}, None  # Default to valid if parsing fails

def process_support_ticket(ticket_text):
    """
    Orchestrates the full pipeline:
    1. LLM Call 1: Analyze Support Ticket
    2. Judge 1: Validate analysis (with retries)
    3. LLM Call 2: Generate troubleshooting steps
    4. Judge 2: Validate steps (with retries)
    5. LLM Call 3: Generate final email
    6. Return complete result
    """

    # === STEP 1: LLM Call 1 - Analyze Support Ticket ===
    logging.info("Step 1/6: Analyzing ticket...")
    analysis_prompt = prompt_templates.get_analysis_prompt(ticket_text)
    analysis_messages = [{"role": "user", "content": analysis_prompt}]
    analysis_json_str, error = query_chat_model(analysis_messages, LLM_MODEL, is_json=True)
    if error:
        return None, error
    try:
        analysis = json.loads(analysis_json_str)
    except json.JSONDecodeError:
        logging.error(f"Failed to parse JSON from analysis model: {analysis_json_str}")
        return None, {"error": "Failed to get a valid analysis from the AI model."}
    logging.info(f"Analysis complete: {analysis}")

    # === STEP 2: Judge 1 - Validate Analysis ===
    logging.info("Step 2/6: Validating analysis...")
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
    logging.info("Step 3/6: Generating troubleshooting steps...")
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
    logging.info("Step 4/6: Validating troubleshooting steps...")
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
    logging.info("Step 5/6: Generating customer email...")
    email_prompt = prompt_templates.get_email_generation_prompt(ticket_text, analysis, routing_decision)
    email_messages = [{"role": "user", "content": email_prompt}]
    customer_email_preview, error = query_chat_model(email_messages, LLM_MODEL)
    if error:
        return None, error
    logging.info("Customer email preview generated.")

    # === STEP 6: Final Response Assembly ===
    logging.info("Step 6/6: Assembling final response...")
    response_data = {
        "analysis": analysis,
        "routing": {"decision": routing_decision},
        "agent_guidance": {"type": guidance_type, "guidance": agent_guidance},
        "customer_response": {"email_preview": customer_email_preview}
    }

    logging.info("Pipeline completed successfully.")
    return response_data, None