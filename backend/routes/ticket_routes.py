"""
Ticket Processing API Routes

This blueprint handles all routes related to ticket submission and processing.
It is responsible for input validation and invoking the appropriate service.
"""
from flask import Blueprint, request, jsonify, send_file
from io import BytesIO
from email.mime.text import MIMEText
from datetime import datetime
from services.ticket_processing_service import process_support_ticket

# Create a Blueprint
ticket_bp = Blueprint('ticket_bp', __name__, url_prefix='/api')

@ticket_bp.route('/ticket', methods=['POST'])
def handle_process_ticket():
    """
    API endpoint to process a new support ticket.
    It validates the input and passes it to the ticket processing service.
    """
    data = request.get_json()
    # --- Input Validation ---
    if not data or not data.get('ticket_text') or not data['ticket_text'].strip():
        return jsonify({"error": "ticket_text is a required non-empty field"}), 400

    ticket_text = data['ticket_text']
    if len(ticket_text) > 2000:
        return jsonify({"error": "ticket_text exceeds maximum length of 2000 characters"}), 400

    result, error = process_support_ticket(ticket_text)

    if error:
        return jsonify(error), 502 # 502 Bad Gateway indicates an upstream API error

    return jsonify(result)

@ticket_bp.route('/process-ticket', methods=['POST'])
def handle_process_ticket_pipeline():
    """
    API endpoint to process a ticket through the full validation pipeline.
    This endpoint orchestrates: Analysis -> Judge 1 -> Steps -> Judge 2 -> Email
    """
    data = request.get_json()
    # --- Input Validation ---
    if not data or not data.get('ticket_text') or not data['ticket_text'].strip():
        return jsonify({"error": "ticket_text is a required non-empty field"}), 400

    ticket_text = data['ticket_text']
    if len(ticket_text) > 2000:
        return jsonify({"error": "ticket_text exceeds maximum length of 2000 characters"}), 400

    result, error = process_support_ticket(ticket_text)

    if error:
        return jsonify(error), 502

    return jsonify(result)

@ticket_bp.route('/draft-email', methods=['POST'])
def handle_draft_email():
    """
    API endpoint to download the generated email as a draft (.eml file).
    Accepts the email content and returns it as an EML file.
    """
    data = request.get_json()

    if not data or not data.get('email_content'):
        return jsonify({"error": "email_content is required"}), 400

    email_content = data['email_content']

    # Create MIME message for .eml format
    msg = MIMEText(email_content, 'plain')
    msg['Subject'] = data.get('subject', 'Customer Support Response')
    msg['From'] = data.get('from_email', 'support@company.com')
    msg['To'] = data.get('to_email', '')
    msg['Date'] = datetime.now().strftime('%a, %d %b %Y %H:%M:%S +0000')

    # Convert to bytes
    eml_content = msg.as_string().encode('utf-8')
    eml_file = BytesIO(eml_content)

    return send_file(
        eml_file,
        mimetype='message/rfc822',
        as_attachment=True,
        download_name='customer_response_draft.eml'
    )