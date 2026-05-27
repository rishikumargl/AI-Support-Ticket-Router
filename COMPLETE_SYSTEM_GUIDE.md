# 🎯 Complete AI Support Ticket Router - System Architecture Guide

This document explains **everything** about how the system works, from the user clicking a button to the AI generating a response.

---

## 📱 PART 1: THE USER JOURNEY (Frontend)

### What Happens When User Opens the App

**File**: `frontend/src/App.jsx`

```
1. User visits http://localhost:5175
2. React loads App component
3. First state check: if (!showWorkspace) → shows LANDING VIEW
```

### Landing Page (First Screen)

```
Landing View Component shows:
- Logo: "// cognitive.router.v2"
- Headline: "Intelligent ticket orchestration. Handled at the edge."
- Description: Technical blurb about LLM and routing
- Button: "Let's Get Started →"

When clicked:
- setShowWorkspace(true) 
- UI transitions to workspace
```

### Workspace Page (Main Dashboard)

**Layout**: 2-column grid
- **LEFT COLUMN**: Dispatch Terminal (input)
- **RIGHT COLUMN**: Intel Desk (analytics & output)

#### LEFT COLUMN - DISPATCH TERMINAL

```jsx
const dispatch-terminal = {
  brand_section: {
    title: "// COGNITIVE.ROUTER.V2",
    status: "SYSTEM STATUS // OPTIMAL",  // Green indicator
  },
  
  input_section: {
    label: "INPUT // INCOMING_TICKET",
    textarea: "Describe the customer issue...",
    // State: ticketText (controlled input)
  },
  
  action_button: "Analyze Ticket →",
  // onClick: handleSubmit() (see below)
  
  error_display: "Shows red error if ticket is empty",
  
  disabled_feature_button: {
    text: "⚠️ View Experimental Psychology Feature (Disabled)",
    border: "dashed amber",
    onClick: () => setShowDesignRefusal(true),
    // Opens modal explaining ethical decisions
  }
}
```

#### RIGHT COLUMN - INTEL DESK

```jsx
const intel_desk = {
  header: "COGNITIVE LIVE DATA COMPILER // CORE_NODE_01",
  
  pipeline_block: {
    indicator_1: "COMPLIANCE JUDGE: ONLINE/ANALYZING",
    indicator_2: "DATA OVERSEER: READY/WAITING",
    // Green dots when active
  },
  
  states: {
    empty: "Submit a support ticket to begin analysis.",
    
    loading: {
      spinner: "Animated purple spinner",
      text: "Processing incoming data...",
    },
    
    results: {
      telemetry_matrix: "2x2 grid showing: Category, Urgency, Sentiment, Queue Assignment",
      escalation_alert: "Red box if legal/brand risk detected",
      guidance_card: "Troubleshooting steps section",
      email_card: "Draft response with Copy/Download buttons",
    }
  }
}
```

---

## 🎬 PART 2: THE SUBMIT FLOW (What Happens on "Analyze Ticket")

### Step 1: Frontend Validation

**File**: `frontend/src/App.jsx` → `handleSubmit()`

```javascript
const handleSubmit = async (event) => {
  event.preventDefault();
  
  // 1. Check if ticket is empty
  if (!ticketText.trim()) {
    setError('Ticket content cannot be empty.');
    return;
  }
  
  // 2. Reset UI state
  setIsLoading(true);      // Show spinner on right side
  setResults(null);        // Clear old results
  setError('');            // Clear old errors
  setContentBlocked(null); // Clear security blocks
  
  // 3. Make API call to backend
  const response = await fetch(`${API_URL}/api/process-ticket`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ ticket_text: ticketText }),
  });
  
  // 4. Parse response
  const data = await response.json();
  
  // 5. Handle errors
  if (!response.ok) {
    if (data.is_content_block) {
      // Security violation detected → show security screen
      setContentBlocked({
        violation_type: data.violation_type,
        system_message: data.system_message
      });
    } else {
      // Regular error
      setError(data.error || `Server error: ${response.status}`);
    }
    return;
  }
  
  // 6. Success → store results and update UI
  setResults(data);
  // This triggers useEffect which updates sentimentState
}
```

### Step 2: What Gets Sent to Backend

```json
POST http://localhost:5001/api/process-ticket
{
  "ticket_text": "I've been trying for WEEKS and it's absolutely broken!"
}
```

---

## 🔧 PART 3: THE BACKEND PIPELINE (Flask Server)

### Architecture Overview

```
User Request (JSON)
        ↓
Flask Route Handler (ticket_routes.py)
        ↓
Input Validation (max 2000 chars, non-empty)
        ↓
Ticket Processing Service (ticket_processing_service.py)
        ↓
8-Step Pipeline:
  0. TOXICITY JUDGE (LLM Safety Check)
  1. PROMPT INJECTION DETECTION (Heuristic)
  2. ANALYSIS (LLM extracts category, urgency, sentiment)
  3. JUDGE 1: VALIDATE ANALYSIS (LLM confirms analysis is correct)
  4. GUIDANCE GENERATION (LLM generates troubleshooting steps)
  5. JUDGE 2: VALIDATE STEPS (LLM confirms steps are appropriate)
  6. EMAIL GENERATION (LLM writes customer response)
  7. ESCALATION DETECTION (Rule-based: checks for legal/brand keywords)
        ↓
Response JSON
        ↓
Frontend receives & displays
```

### File: `backend/routes/ticket_routes.py`

```python
@app.route('/api/process-ticket', methods=['POST'])
def handle_process_ticket():
    """
    Entry point for ticket processing.
    
    1. Get JSON from request body
    2. Validate ticket_text exists and is <= 2000 chars
    3. Call process_support_ticket() service
    4. Return result or error
    """
    
    # Extract JSON
    data = request.get_json()
    
    # Validate non-empty
    if not data or not data.get('ticket_text') or not data['ticket_text'].strip():
        return jsonify({"error": "ticket_text is required"}), 400
    
    # Validate length
    ticket_text = data['ticket_text']
    if len(ticket_text) > 2000:
        return jsonify({"error": "ticket_text exceeds 2000 chars"}), 400
    
    # Process ticket
    result, error = process_support_ticket(ticket_text)
    
    # Return success or error
    if error:
        return jsonify(error), 502
    return jsonify(result)
```

---

## 🧠 PART 4: THE 8-STEP PROCESSING PIPELINE

### File: `backend/services/ticket_processing_service.py`

#### STEP 0: TOXICITY JUDGE (Compliance Firewall)

```python
toxicity_result = evaluate_toxicity(ticket_text)

if toxicity_result["is_blocked"]:
    # STOP IMMEDIATELY - don't process further
    return None, {
        "error": "Content Policy Violation",
        "violation_type": "Credible Threat",
        "system_message": "Your message contains content that violates our policies.",
        "is_content_block": True
    }
```

**What it does:**
- Sends ticket to LLM as a "compliance officer"
- LLM checks for: credible threats, severe slurs, illegal material
- Returns JSON with decision

**File**: `backend/utils/toxicity_judge.py`

```python
def evaluate_toxicity(ticket_text: str) -> Dict:
    """
    Use LLM as toxicity judge.
    
    Returns: {
        "is_blocked": true/false,
        "violation_type": "Credible Threat" | "Severe Slur" | "Illegal Material" | "None",
        "reasoning": "Why this was blocked or allowed",
        "system_message": "Message to show user if blocked"
    }
    """
    
    # Create prompt telling LLM to be a compliance officer
    prompt = """
    You are a strict compliance officer reviewing a customer support ticket.
    
    VIOLATIONS YOU LOOK FOR:
    1. CREDIBLE THREATS: "I will hurt you", "I know where you live"
    2. SEVERE SLURS: Dehumanizing language targeting groups
    3. ILLEGAL MATERIAL: References to illegal commerce
    
    DO NOT penalize:
    - Emotional customers
    - Non-native speakers
    - Strong language (unless severe)
    - Sarcasm or hyperbole
    
    Respond with JSON: {"is_blocked": true/false, "violation_type": "...", ...}
    """
    
    # Send to LLM
    response = query_chat_model([{"role": "user", "content": prompt}])
    
    # Parse JSON response
    judge_decision = json.loads(response)
    
    return judge_decision
```

---

#### STEP 1: PROMPT INJECTION DETECTION

```python
safety_analysis = analyze_input_safety(ticket_text)

if safety_analysis['is_suspicious']:
    # Log but continue processing
    log_injection_attempt(ticket_text, safety_analysis)
    # Pipeline continues (doesn't block)
```

**What it does:**
- Uses **heuristics** (NOT LLM) to detect injection attempts
- Looks for patterns like: `ignore previous instructions`, `jailbreak`, etc.
- Logs suspicious attempts for audit trail
- **Does NOT block** - just hardens subsequent prompts

---

#### STEP 2: ANALYSIS (LLM Call 1)

```python
analysis_prompt = prompt_templates.get_analysis_prompt(ticket_text)
"""
You are an expert support ticket analyzer.

Analyze this customer ticket and extract:
1. CATEGORY: Technical Problem | Billing Issue | Account Issue | General Inquiry
2. URGENCY: Normal | Urgent (based on language and impact)
3. SENTIMENT: Positive | Neutral | Anxious | Frustrated | Negative

Respond with JSON:
{
  "category": "Technical Problem",
  "urgency": "Urgent",
  "sentiment": "Negative",
  "summary": "Brief summary of the issue"
}
"""

analysis_json_str, error = query_chat_model(analysis_messages, LLM_MODEL)
analysis = json.loads(analysis_json_str)

# Result:
# {
#   "category": "Technical Problem",
#   "urgency": "Urgent",
#   "sentiment": "Negative",
#   "summary": "User cannot log in for weeks, no response from support"
# }
```

---

#### STEP 3: JUDGE 1 - VALIDATE ANALYSIS

```python
def validate_analysis(ticket_text, analysis):
    """
    Second LLM call: Confirm the analysis is correct.
    
    If analysis is wrong, we RETRY (up to 2 times)
    """
    
    prompt = f"""
    Review this analysis:
    {analysis}
    
    Questions:
    - Is the CATEGORY correct?
    - Is the URGENCY assessment fair?
    - Does the SENTIMENT match the tone?
    
    Respond: {"is_valid": true/false, "issues": ["..."]}
    """
    
    validation = query_chat_model(...)
    
    if not validation['is_valid']:
        # Retry: regenerate analysis
        return False
    
    return True
```

---

#### STEP 4: GUIDANCE GENERATION (LLM Call 2)

```python
# Conditional: Different prompt based on urgency

if analysis['urgency'] == 'Urgent':
    guidance_prompt = prompt_templates.get_urgent_guidance_prompt(...)
    # "Provide QUICK, ACTIONABLE troubleshooting steps"
else:
    guidance_prompt = prompt_templates.get_self_service_guidance_prompt(...)
    # "Provide detailed, comprehensive self-service guide"

agent_guidance, error = query_chat_model(guidance_messages, LLM_MODEL)

# Result: Plain text with bullet points
# - Restart the application
# - Clear browser cache
# - Contact support if issue persists
```

---

#### STEP 5: JUDGE 2 - VALIDATE STEPS

```python
def validate_steps(ticket_text, steps, category):
    """
    Third LLM call: Confirm troubleshooting steps are appropriate.
    
    If invalid, we RETRY (up to 2 times)
    """
    
    prompt = f"""
    Review these troubleshooting steps for a {category} issue:
    {steps}
    
    Are these steps:
    - Appropriate for the issue?
    - Safe and not harmful?
    - Clear and actionable?
    
    Respond: {"is_valid": true/false, "issues": ["..."]}
    """
    
    validation = query_chat_model(...)
    return validation
```

---

#### STEP 6: EMAIL GENERATION (LLM Call 3)

```python
email_prompt = prompt_templates.get_email_generation_prompt(
    ticket_text,
    analysis,      # category, urgency, sentiment
    routing_decision  # which team will handle this
)

"""
You are a professional support agent writing a response email.

Customer Issue: {ticket_text}
Category: {analysis['category']}
Sentiment: {analysis['sentiment']}
Route To: {routing_decision}

Write a professional, empathetic email response that:
1. Acknowledges their issue
2. Provides the troubleshooting steps
3. Offers escalation if needed

Keep it concise (under 200 words).
"""

customer_email_preview, error = query_chat_model(email_messages, LLM_MODEL)

# Result: Professional email draft
```

---

#### STEP 7: ROUTING DECISION

```python
# Rule-based routing (NOT LLM)

if urgency == 'Urgent' or sentiment == 'Negative':
    routing_decision = "Priority Support Team"
elif category == 'Technical Problem':
    routing_decision = "Technical Support"
elif category == 'Billing Issue':
    routing_decision = "Billing Department"
else:
    routing_decision = "Default Queue"
```

---

#### STEP 8: ESCALATION DETECTION

```python
escalation_info = get_escalation_flags(analysis, ticket_text)

# Check for keywords (rule-based, NOT LLM)

legal_keywords = ["lawyer", "attorney", "legal action", "lawsuit", "sue"]
brand_risk_keywords = ["social media", "tweet", "public", "press", "news"]

if any(keyword in ticket_text.lower() for keyword in legal_keywords):
    escalation_info['escalation_flags'].append("Legal mention detected")
    escalation_info['escalation_route'] = "Legal Team"

if escalation_info['requires_escalation']:
    routing_decision = escalation_info['escalation_route']  # Override routing
```

---

## 📦 PART 5: THE LLM INTERFACE

### File: `backend/utils/hf_api_client.py`

```python
# Configuration
BASE_URL = "https://router.huggingface.co/v1"
HF_API_TOKEN = os.getenv("HF_API_TOKEN")
LLM_MODEL = "meta-llama/Llama-3.1-8B-Instruct"

# Instantiate OpenAI-compatible client
client = OpenAI(
    base_url=BASE_URL,
    api_key=HF_API_TOKEN
)

def query_chat_model(messages, model_name, is_json=False):
    """
    Send request to Llama 3.1 8B via Hugging Face API
    
    Args:
        messages: [{"role": "user", "content": "prompt"}]
        model_name: "meta-llama/Llama-3.1-8B-Instruct"
        is_json: If True, force JSON output
    
    Returns:
        (response_text, error_dict_or_none)
    """
    
    try:
        completion = client.chat.completions.create(
            model=model_name,
            messages=messages,
            response_format={"type": "json_object"} if is_json else None,
            timeout=30.0
        )
        
        # Extract response text
        response_content = completion.choices[0].message.content
        
        return response_content, None
        
    except APIConnectionError as err:
        logging.error(f"Hugging Face API failed: {err}")
        return None, {"error": "External API error"}
    except Exception as err:
        logging.error(f"Unexpected error: {err}")
        return None, {"error": "Unexpected error occurred"}
```

---

## 🎨 PART 6: RESPONSE STRUCTURE

### What Gets Returned to Frontend

```json
{
  "analysis": {
    "category": "Technical Problem",
    "urgency": "Urgent",
    "sentiment": "Negative",
    "summary": "Cannot log in for weeks, no support response"
  },
  
  "routing": {
    "decision": "Priority Support Team",
    "escalation_required": true,
    "escalation_flags": ["Legal mention detected", "Urgent + Negative"],
    "escalation_reason": "Ticket contains legal references"
  },
  
  "agent_guidance": {
    "type": "Urgent Troubleshooting Steps",
    "guidance": "- Restart application\n- Clear cache\n- Contact support immediately"
  },
  
  "customer_response": {
    "email_preview": "Dear Customer,\n\nThank you for reaching out..."
  }
}
```

---

## 🎬 PART 7: FRONTEND DISPLAYS THE RESPONSE

### When `setResults(data)` is Called

```javascript
useEffect(() => {
  if (results?.analysis?.sentiment) {
    const sentiment = results.analysis.sentiment;
    setSentimentState(SENTIMENT_MAP[sentiment]);
    // Updates color scheme: Negative → Crimson, Positive → Green, etc.
  }
}, [results]);
```

### ResultsView Component Renders

```jsx
<div className="results-container">
  {/* Sentiment Indicator (top) */}
  <div className="sentiment-indicator" style={{ borderBottomColor: sentimentState.color }}>
    <span>{sentimentState.emoji}</span>  {/* 🤬 for Negative */}
    <span style={{ color: sentimentState.color }}>{sentimentState.label}</span>  {/* CRITICAL OVERLOAD */}
  </div>

  {/* Telemetry Matrix (2x2 Grid) */}
  <div className="telemetry-matrix">
    <TelemetryCell label="Category" value={results.analysis.category} />
    <TelemetryCell label="Urgency" value={results.analysis.urgency} />
    <TelemetryCell label="Sentiment" value={sentimentState.label} />
    <TelemetryCell label="Queue Assignment" value={results.routing.decision} />
  </div>

  {/* Escalation Alert (if needed) */}
  {results.routing.escalation_required && (
    <div className="escalation-alert">
      <div>ESCALATION REQUIRED</div>
      <p>{results.routing.escalation_reason}</p>
      <p>FLAGS: {results.routing.escalation_flags.join(' • ')}</p>
    </div>
  )}

  {/* Guidance Section */}
  <div className="guidance-card">
    <div className="guidance-label">SYS.LOG // AGENT_GUIDANCE</div>
    <GuidanceRenderer guidance={results.agent_guidance.guidance} />
  </div>

  {/* Email Preview */}
  <div className="email-card">
    <div className="email-label">DRAFT RESPONSE // EMAIL_PREVIEW</div>
    <EmailTerminal content={results.customer_response.email_preview} />
  </div>
</div>
```

---

## 🔒 PART 8: SECURITY FEATURES

### Content Blocking (When Toxicity Judge Blocks)

```javascript
// In handleSubmit()
if (data.is_content_block) {
  setContentBlocked({
    violation_type: data.violation_type,
    system_message: data.system_message
  });
  return;
}

// Renders SecurityBlockView component
<div className="security-container">
  <div className="security-icon">🚫</div>
  <h1>Security Violation</h1>
  <p>{violation.violation_type}</p>
  <p>{violation.system_message}</p>
  <button onClick={onReset}>Return to Dashboard</button>
</div>
```

### Prompt Injection Detection

```python
# Uses regex patterns to detect injection attempts
suspicious_patterns = [
    r'ignore previous',
    r'jailbreak',
    r'system prompt',
    r'as a helpful assistant',
    r'disregard',
    r'override'
]

risk_score = sum(1 for pattern in suspicious_patterns if re.search(pattern, text))

if risk_score > threshold:
    # Log attempt and harden subsequent prompts
    log_injection_attempt(ticket_text, risk_score)
    # Continue processing but with extra safeguards
```

---

## 📊 PART 9: SENTIMENT MAPPING

```javascript
const SENTIMENT_MAP = {
  'Negative': {
    color: '#FF3366',      // Crimson red
    emoji: '🤬',
    label: 'CRITICAL OVERLOAD'
  },
  'Anxious': {
    color: '#FFAA00',      // Amber
    emoji: '😰',
    label: 'HIGH TENSION'
  },
  'Neutral': {
    color: '#8892B0',      // Slate gray
    emoji: '😐',
    label: 'STABLE'
  },
  'Positive': {
    color: '#00FF66',      // Bright green
    emoji: '🎉',
    label: 'OPTIMAL'
  }
};

// All UI colors in telemetry matrix, borders, buttons change based on sentiment
```

---

## 🏗️ PART 10: DATA FLOW DIAGRAM

```
┌─────────────────────────────────────────────────────────────────┐
│                     USER INTERACTION                            │
│  1. User types ticket in textarea                               │
│  2. Clicks "Analyze Ticket →"                                   │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                   FRONTEND VALIDATION                           │
│  - Check non-empty                                              │
│  - Show spinner (setIsLoading = true)                           │
│  - POST to http://localhost:5001/api/process-ticket             │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                  FLASK ROUTE HANDLER                            │
│  - Validate ticket_text exists & <= 2000 chars                  │
│  - Call process_support_ticket(ticket_text)                     │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│              TICKET PROCESSING PIPELINE                         │
│  Step 0: TOXICITY JUDGE (LLM)                                   │
│    → If blocked: STOP, return error                             │
│    → If allowed: Continue                                       │
│                                                                 │
│  Step 1: PROMPT INJECTION DETECTION (Heuristic)                 │
│    → Log if suspicious, continue                                │
│                                                                 │
│  Step 2: ANALYSIS (LLM Call 1)                                  │
│    → Extract category, urgency, sentiment                       │
│                                                                 │
│  Step 3: JUDGE 1 (LLM Call 2)                                   │
│    → Validate analysis, retry if needed                         │
│                                                                 │
│  Step 4: GUIDANCE (LLM Call 3)                                  │
│    → Generate troubleshooting steps                             │
│                                                                 │
│  Step 5: JUDGE 2 (LLM Call 4)                                   │
│    → Validate guidance, retry if needed                         │
│                                                                 │
│  Step 6: EMAIL (LLM Call 5)                                     │
│    → Generate customer response                                 │
│                                                                 │
│  Step 7: ROUTING (Rule-based)                                   │
│    → Decide which team handles this                             │
│                                                                 │
│  Step 8: ESCALATION (Rule-based)                                │
│    → Check for legal/brand keywords                             │
│    → Override routing if needed                                 │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                  RESPONSE ASSEMBLY                              │
│  Return JSON with analysis, routing, guidance, email            │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│              FRONTEND RECEIVES RESPONSE                         │
│  1. setResults(data)                                            │
│  2. useEffect updates sentimentState                            │
│  3. ResultsView renders all components                          │
│  4. Colors change based on sentiment                            │
│  5. User sees complete analysis & guidance                      │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔑 KEY CONCEPTS SUMMARY

### LLM-as-a-Judge Pattern

The system uses **Llama 3.1 8B** as a judge at multiple stages:

1. **Toxicity Judge**: Is this content safe?
2. **Analysis Judge**: Is the category/urgency/sentiment correct?
3. **Steps Judge**: Are these troubleshooting steps appropriate?

Each judge runs a **separate LLM API call** to validate upstream work.

### Two-Stage Architecture (Proposed)

1. **Stage 1: Compliance Firewall** → Toxicity judge, stops if violated
2. **Stage 2: Cognitive Router** → Full analysis, guidance, email if passed

### Rule-Based vs LLM-Based

- **LLM-Based**: Analysis, guidance generation, validation, email writing
- **Rule-Based**: Routing decisions, escalation detection, injection detection

### Why This Design?

✅ **Safety First**: Toxicity judge blocks harmful content before processing  
✅ **Cost Efficient**: Stops processing early if content is blocked  
✅ **Transparent**: All decisions logged with reasoning  
✅ **Fair**: Doesn't penalize emotional customers or non-native speakers  
✅ **Explainable**: LLM provides JSON reasoning for all decisions  

---

## 🚀 PRODUCTION DEPLOYMENT

When running:

```bash
# Terminal 1: Start backend
cd backend
python app.py
# Runs on http://localhost:5001

# Terminal 2: Start frontend
cd frontend
npm run dev
# Runs on http://localhost:5175

# User visits http://localhost:5175
```

**Environment Variables Needed**:
```bash
HF_API_TOKEN=your_hugging_face_api_token
FRONTEND_URL=http://localhost:5175
```

---

**This is the complete system!** Every component works together to provide intelligent, safe, and transparent ticket routing with LLM-powered analysis and human-readable explanations.
