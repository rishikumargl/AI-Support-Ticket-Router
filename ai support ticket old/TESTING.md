# AI Support Ticket Router - Testing Strategy

This document outlines the testing strategy and specific test cases for the AI Support Ticket Router application. The tests are divided into three main categories: Backend API/Integration Tests, Backend Service Unit Tests, and Frontend Component/E2E Tests.

## 1. Backend API & Integration Tests (`/backend`)

These tests focus on the Flask API endpoints, primarily validating input, error handling, and the overall flow.

### Endpoint: `POST /api/ticket`

| Test Case Description | Request Body | Expected Status Code | Expected Response Body |
| :--- | :--- | :--- | :--- |
| **Happy Path** | `{"ticket_text": "I can't access my account."}` | `200 OK` | A full JSON object with `analysis`, `routing`, `agent_guidance`, and `customer_response`. |
| **Empty Body** | `{}` | `400 Bad Request` | `{"error": "ticket_text is a required non-empty field"}` |
| **Missing `ticket_text` key** | `{"other_key": "value"}` | `400 Bad Request` | `{"error": "ticket_text is a required non-empty field"}` |
| **Empty `ticket_text`** | `{"ticket_text": ""}` | `400 Bad Request` | `{"error": "ticket_text is a required non-empty field"}` |
| **Whitespace `ticket_text`** | `{"ticket_text": "   "}` | `400 Bad Request` | `{"error": "ticket_text is a required non-empty field"}` |
| **Exceeds Max Length** | `{"ticket_text": "a" * 2001}` | `400 Bad Request` | `{"error": "ticket_text exceeds maximum length of 2000 characters"}` |
| **Upstream API Failure** | `{"ticket_text": "Valid text"}` | `502 Bad Gateway` | `{"error": "An external API error occurred: ..."}` (Simulated by mocking the LLM client) |

### Endpoint: `POST /api/process-ticket`

This is the main endpoint used by the frontend for the complete validation pipeline.

| Test Case Description | Request Body | Expected Status Code | Expected Response Body |
| :--- | :--- | :--- | :--- |
| **Happy Path** | `{"ticket_text": "I can't access my account."}` | `200 OK` | Full response with `analysis`, `routing`, `agent_guidance` (with Judge 1 & 2 validation), and `customer_response`. |
| **Empty Body** | `{}` | `400 Bad Request` | `{"error": "ticket_text is a required non-empty field"}` |
| **Missing `ticket_text` key** | `{"other_key": "value"}` | `400 Bad Request` | `{"error": "ticket_text is a required non-empty field"}` |
| **Empty `ticket_text`** | `{"ticket_text": ""}` | `400 Bad Request` | `{"error": "ticket_text is a required non-empty field"}` |
| **Whitespace `ticket_text`** | `{"ticket_text": "   "}` | `400 Bad Request` | `{"error": "ticket_text is a required non-empty field"}` |
| **Exceeds Max Length** | `{"ticket_text": "a" * 2001}` | `400 Bad Request` | `{"error": "ticket_text exceeds maximum length of 2000 characters"}` |
| **Upstream API Failure** | `{"ticket_text": "Valid text"}` | `502 Bad Gateway` | `{"error": "An external API error occurred: ..."}` |

### Endpoint: `POST /api/draft-email`

This endpoint handles email draft generation.

| Test Case Description | Request Body | Expected Status Code | Expected Response |
| :--- | :--- | :--- | :--- |
| **Happy Path** | `{"email_content": "Dear customer...", "subject": "...", "from_email": "...", "to_email": "..."}` | `200 OK` | EML file download with correct MIME headers |
| **Missing email_content** | `{"subject": "..."}` | `400 Bad Request` | `{"error": "email_content is required"}` |
| **Empty email_content** | `{"email_content": ""}` | `200 OK` | EML file with empty body |

## 2. Backend Service Unit Tests (`/backend/services`)

These tests focus on the core business logic in `ticket_processing_service.py`. The `query_chat_model` function should be mocked to simulate various LLM responses and test the service's orchestration and conditional logic.

### Function: `validate_analysis(ticket_text, analysis)` - Judge 1

#### Test Scenarios

1. **Valid Analysis Passes Validation:**
   - **Mock LLM Response:** `{"is_valid": true}`
   - **Assert:** Returns the validation object with `is_valid: true`

2. **Invalid Analysis Gets Flagged:**
   - **Mock LLM Response:** `{"is_valid": false, "issues": ["Missing category", "Invalid urgency"]}`
   - **Assert:** Returns the validation object with issues listed

3. **JSON Parse Error Falls Back to Valid:**
   - **Mock LLM Response:** Non-JSON string
   - **Assert:** Returns `{"is_valid": true}` as default fallback

### Function: `validate_steps(ticket_text, steps, category)` - Judge 2

#### Test Scenarios

1. **Valid Steps Pass Validation:**
   - **Mock LLM Response:** `{"is_valid": true}`
   - **Assert:** Returns the validation object with `is_valid: true`

2. **Invalid Steps Get Flagged:**
   - **Mock LLM Response:** `{"is_valid": false, "issues": ["Step 1 unclear", "Missing prerequisites"]}`
   - **Assert:** Returns the validation object with issues listed

3. **JSON Parse Error Falls Back to Valid:**
   - **Mock LLM Response:** Non-JSON string
   - **Assert:** Returns `{"is_valid": true}` as default fallback

### Function: `process_support_ticket(ticket_text)`

#### Complete Pipeline Test Scenarios

1. **Successful "Urgent" Workflow with Judge Validations:**
   - **Mock LLM Call 1 (Analysis):** Return `{"category": "Account Access", "urgency": "Urgent", "sentiment": "Negative"}`
   - **Mock Judge 1 (Validation):** Return `{"is_valid": true}`
   - **Mock LLM Call 2 (Guidance):** Return urgent troubleshooting steps
   - **Mock Judge 2 (Validation):** Return `{"is_valid": true}`
   - **Mock LLM Call 3 (Email):** Return draft email
   - **Assert:**
     - `get_urgent_guidance_prompt` is called (not self-service)
     - Routing decision is `Priority Support Team`
     - `guidance_type: "Urgent Troubleshooting Steps"`
     - Both Judge 1 and Judge 2 validations passed

2. **Successful "Self-Service" Workflow with Judge Validations:**
   - **Mock LLM Call 1 (Analysis):** Return `{"category": "Product Question", "urgency": "Low", "sentiment": "Neutral"}`
   - **Mock Judge 1 (Validation):** Return `{"is_valid": true}`
   - **Mock LLM Call 2 (Guidance):** Return self-service steps
   - **Mock Judge 2 (Validation):** Return `{"is_valid": true}`
   - **Mock LLM Call 3 (Email):** Return draft email
   - **Assert:**
     - `get_self_service_guidance_prompt` is called
     - Routing decision is `Default Queue`
     - `guidance_type: "Detailed Self-Service Guidance"`
     - Both Judge 1 and Judge 2 validations passed

3. **Judge 1 Fails, Retries Analysis (MAX_RETRIES = 2):**
   - **Mock LLM Call 1:** Return valid analysis
   - **Mock Judge 1 (Attempt 1):** Return `{"is_valid": false, "issues": ["Invalid category"]}`
   - **Mock LLM Call 1 (Retry):** Return improved analysis
   - **Mock Judge 1 (Attempt 2):** Return `{"is_valid": true}`
   - **Assert:**
     - `query_chat_model` for analysis is called twice
     - Continues to next stages after Judge 1 passes
     - Final result contains the corrected analysis

4. **Judge 2 Fails, Retries Steps (MAX_RETRIES = 2):**
   - **Mock LLM Call 1 (Analysis):** Return valid analysis
   - **Mock Judge 1:** Return `{"is_valid": true}`
   - **Mock LLM Call 2 (Guidance):** Return steps
   - **Mock Judge 2 (Attempt 1):** Return `{"is_valid": false, "issues": ["Steps too vague"]}`
   - **Mock LLM Call 2 (Retry):** Return improved steps
   - **Mock Judge 2 (Attempt 2):** Return `{"is_valid": true}`
   - **Assert:**
     - `query_chat_model` for guidance is called twice
     - Continues to email generation after Judge 2 passes
     - Final result contains the corrected steps

5. **Max Retries Exceeded for Judge 1:**
   - **Mock Judge 1:** Always return `{"is_valid": false}` (2+ times)
   - **Assert:**
     - After MAX_RETRIES (2) attempts, proceeds with current analysis
     - Warning logged: "Max retries exceeded for analysis validation. Proceeding with current analysis."
     - Pipeline completes successfully

6. **Max Retries Exceeded for Judge 2:**
   - **Mock Judge 2:** Always return `{"is_valid": false}` (2+ times)
   - **Assert:**
     - After MAX_RETRIES (2) attempts, proceeds with current steps
     - Warning logged: "Max retries exceeded for steps validation. Proceeding with current steps."
     - Pipeline completes successfully

7. **Routing Logic Verification:**
   - Simulate different analysis results and verify the `routing_decision`:
     - `urgency: 'Urgent'` -> `Priority Support Team`
     - `sentiment: 'Negative'` -> `Priority Support Team`
     - `category: 'Technical Problem'` -> `Technical Support`
     - `category: 'Billing Issue'` -> `Billing Department`
     - `category: 'General Inquiry'` -> `Default Queue`

8. **Error Handling: LLM Call 1 (Analysis) Fails:**
   - **Mock LLM Call 1:** Return an error tuple `(None, {"error": "API Failure"})`
   - **Assert:** The service function immediately returns the error without making further LLM calls

9. **Error Handling: Judge 1 Fails:**
   - **Mock LLM Call 1:** Return valid analysis
   - **Mock Judge 1:** Return an error tuple
   - **Assert:** The service function returns the error immediately

10. **Error Handling: Invalid JSON from Analysis:**
    - **Mock LLM Call 1:** Return a non-JSON string like `"This is not JSON"`
    - **Assert:** The function catches the `JSONDecodeError` and returns `{"error": "Failed to get a valid analysis from the AI model."}`

## 3. Frontend Tests (`/frontend`)

These tests ensure the React UI behaves correctly from a user's perspective, including the new progress display feature.

### Component: `App.jsx`

| Test Case Description | User Action | Mock API Response | Expected UI Outcome |
| :--- | :--- | :--- | :--- |
| **Initial Render** | Load the page. | N/A | The page displays the title, textarea, and an enabled "Process Ticket" button. No progress, results, or errors are visible. |
| **Empty Submission** | Click "Process Ticket" with an empty textarea. | N/A | An error message "Ticket content cannot be empty." appears. No API call is made. |
| **Progress Display - Judge 1** | Enter text and click "Process Ticket". | Delayed 3+ second response | At ~1.5 seconds: Progress shows "✓ Judge 1 validating analysis..." at 35% |
| **Progress Display - Judge 2** | Enter text and click "Process Ticket". | Delayed 3+ second response | At ~4.5 seconds: Progress shows "✓ Judge 2 validating steps..." at 75% |
| **Full Progress Sequence** | Enter text and click "Process Ticket". | Delayed 3+ second response | All 6 progress stages display in order every 1.5 seconds: <br> 1. Analyzing ticket... (15%) <br> 2. ✓ Judge 1 validating analysis... (35%) <br> 3. Generating troubleshooting steps... (55%) <br> 4. ✓ Judge 2 validating steps... (75%) <br> 5. Generating customer email... (95%) <br> 6. ✓ Complete! (100%) |
| **Successful Submission** | 1. Enter text into the textarea.<br>2. Click "Process Ticket". | `200 OK` with valid result data. | 1. The button becomes disabled and shows "Processing...".<br>2. Progress bar appears and cycles through all stages.<br>3. After progress completes (9 seconds), results are displayed correctly in the `ResultsDisplay` component. |
| **Backend Error** | 1. Enter text.<br>2. Click "Process Ticket". | `502 Bad Gateway` with `{"error": "Upstream error"}`. | 1. Progress displays.<br>2. An error message "Upstream error" is displayed.<br>3. Button becomes re-enabled. |
| **Network Error** | 1. Enter text.<br>2. Click "Process Ticket". | Simulate a failed `fetch` call (e.g., network offline). | 1. Progress displays.<br>2. A generic error message like "Failed to fetch" is displayed.<br>3. Button becomes re-enabled. |
| **Textarea Disabled During Processing** | 1. Enter text.<br>2. Click "Process Ticket". | Any response | The textarea becomes disabled (cannot edit) while `isLoading` is true. |
| **Button Disabled During Processing** | 1. Enter text.<br>2. Click "Process Ticket". | Any response | The button becomes disabled and shows "Processing...". |

### Component: `GuidanceSteps.jsx`

This component's logic for parsing the guidance text should be unit tested.

| Test Case Description | Input `guidance` Prop | Expected Outcome |
| :--- | :--- | :--- |
| **Standard Numbered List** | `"1. Step One\nThis is the description.\n2. Step Two\nAnother description."` | Two guidance cards are rendered with correct titles ("Step One", "Step Two") and descriptions. |
| **Bolded Titles** | `"**Step One**\nDescription one.\n**Step Two**\nDescription two."` | Two guidance cards are rendered with correct titles and descriptions. |
| **Mixed Formatting** | `"1. First Step\nDescription.\n**Second Step**\nAnother description."` | Two guidance cards are rendered correctly. |
| **No Description** | `"1. Just a title"` | One guidance card is rendered with the title and no description paragraph. |
| **Empty/Invalid String** | `""` or `"Just random text"` | The component should not crash and should render no cards. |

### Component: `ResultsDisplay.jsx`

| Test Case Description | Props | Expected UI Outcome |
| :--- | :--- | :--- |
| **Display Analysis Cards** | Valid `data.analysis` with category, urgency, sentiment | Three analysis cards render with correct values and emoji icons (📁, ⚡️, 😊) |
| **Display Routing Decision** | Valid `data.routing.decision` | Routing badge displays with "Assigned To:" label and glowing animation |
| **Display Guidance Steps** | Valid `data.agent_guidance` | Agent guidance section displays with correct type ("Urgent Troubleshooting Steps" or "Detailed Self-Service Guidance") and parsed guidance cards |
| **Display Email Preview** | Valid `data.customer_response.email_preview` | Email preview displays in code block with "Download as Draft" button |
| **Download Email Draft** | Click "⬇️ Download as Draft" button | Browser downloads `customer_response_draft.eml` file with correct MIME headers |

## Test Coverage Summary

### Backend Coverage
- ✅ Input validation (empty, missing, whitespace, length limits)
- ✅ Judge 1 validation and retry logic
- ✅ Judge 2 validation and retry logic
- ✅ Max retries exceeded handling
- ✅ Routing decision logic (5 different routes)
- ✅ Error handling at each pipeline stage
- ✅ JSON parsing failures
- ✅ Email draft generation

### Frontend Coverage
- ✅ Initial render state
- ✅ Form validation (empty submission)
- ✅ Progress display for all 6 stages
- ✅ Judge 1 and Judge 2 progress visibility
- ✅ Results display after completion
- ✅ Error handling and display
- ✅ Loading states and disabled inputs
- ✅ Email draft download
- ✅ Guidance parsing and rendering

## Running the Tests

### Backend Tests (if using pytest)
```bash
cd backend
pytest tests/ -v
```

### Frontend Tests (if using Jest/React Testing Library)
```bash
cd frontend
npm test
```

### Manual E2E Testing

1. **Start Backend:**
   ```bash
   cd backend
   python app.py
   ```

2. **Start Frontend:**
   ```bash
   cd frontend
   npm run dev
   ```

3. **Test via Browser:**
   - Open `http://localhost:5179` (or applicable port)
   - Enter a sample ticket: "I can't login to my account. Password reset is not working."
   - Click "Process Ticket"
   - Observe progress bar showing all 6 stages including Judge 1 and Judge 2
   - Verify results display after progress completes
   - Test download email draft functionality
