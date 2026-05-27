# UI Component Reference - Hacker Premium AI Command Center

## 🎯 Quick Navigation

1. [Component Tree](#component-tree)
2. [Layout Specifications](#layout-specifications)
3. [Color & Typography](#color--typography)
4. [Component Showcase](#component-showcase)
5. [Interaction Patterns](#interaction-patterns)

---

## Component Tree

```
App (Root)
├── CommandCenter
│   ├── CCHeader (50px fixed)
│   │   ├── CCTitle + Icon
│   │   └── HeaderOverrideBtn
│   └── CCGrid (2-column layout)
│       ├── IngressTerminal (Left 50%)
│       │   ├── TerminalHeader
│       │   ├── IngressForm
│       │   │   ├── IngressTextarea
│       │   │   └── ExecuteBtn
│       │   ├── TerminalError (if error)
│       │   ├── QuarantineLogBtn
│       │   └── TerminalFooter
│       └── CognitiveUnit (Right 50%)
│           ├── LoadingScanner (if loading)
│           │   ├── ScannerHeader
│           │   ├── ScannerTrack (animated)
│           │   └── ScannerStatus
│           ├── ResultsView (if results)
│           │   ├── PipelineTracker
│           │   │   ├── PipelineHeader (emoji + label)
│           │   │   └── PipelineSteps
│           │   ├── AnalyticsMatrix
│           │   │   ├── MetricBox (x3)
│           │   │   │   ├── MetricLabel
│           │   │   │   └── MetricValue
│           │   │   └── MetricBox...
│           │   ├── RoutingDisplay
│           │   │   ├── RoutingHeader
│           │   │   ├── RoutingTarget
│           │   │   └── EscalationBanner (if escalated)
│           │   ├── IntelBriefing
│           │   │   ├── IntelHeader
│           │   │   └── IntelContent
│           │   │       ├── IntelHeaderLine (for ###)
│           │   │       ├── IntelBullet (for -)
│           │   │       └── IntelParagraph (regular)
│           │   └── EmailCompilerNode
│           │       ├── CompilerHeader
│           │       │   ├── CompilerLabel
│           │       │   └── CompilerActions
│           │       │       ├── CopyBtn
│           │       │       └── DownloadBtn
│           │       └── CompilerContent (pre)
│           └── EmptyUnit (if no results)
└── DesignRefusalModal (if triggered)
    ├── ModalOverlay
    └── ModalContent
        ├── ModalClose
        └── ModalBody
            ├── Title
            ├── RefusalSection
            │   ├── Description
            │   ├── RefusalReasons
            │   │   └── ReasonItem (x3)
            │   ├── RefusalDecision
            │   └── RefusalFeatures
            └── ModalFooter
```

---

## Layout Specifications

### Command Center Grid

```
┌─────────────────────────────────────────┐
│  Header (50px, border-bottom)           │
└─────────────────────────────────────────┘
│                                         │
│   Ingress Terminal  │  Cognitive Unit   │
│   (50% width)       │  (50% width)      │
│                     │                   │
│   • Textarea        │  • Pipeline       │
│   • Button          │  • Metrics        │
│   • Status          │  • Routing        │
│   • Log             │  • Intel          │
│                     │  • Email          │
│                     │                   │
```

### Ingress Terminal (Left Panel)

```
┌─────────────────────────┐
│ INGRESS TERMINAL ● READY│  [Terminal Header]
├─────────────────────────┤
│                         │
│ $ [           ]         │  [Textarea, monospace]
│                         │
├─────────────────────────┤
│  ► EXECUTE ANALYSIS     │  [Button, sentiment border]
│                         │
│  ⚠️ Error message       │  [Error box, if present]
│                         │
├─────────────────────────┤
│ 📋 SYSTEM QUARANTINE LOG│  [Disabled btn, dashed border]
│                         │
├─────────────────────────┤
│ SYS // LLM-AS-JUDGE ... │  [Footer code]
│                         │
└─────────────────────────┘
```

### Cognitive Unit (Right Panel) - Results View

```
┌──────────────────────────────────┐
│ 🤬 CRITICAL OVERLOAD   [Pipeline]│
│ ● TOXICITY ● ANALYSIS            │
│ ● ROUTING  ● FINALIZED           │
├──────────────────────────────────┤
│ SYS.LOG    │ SYS.LOG    │ SYS.LOG│  [3 Metric Boxes]
│ CATEGORY   │ URGENCY    │SENTIMENT
│ Technical  │ Urgent     │ CRITICAL
├──────────────────────────────────┤
│ COGNITIVE ROUTING DECISION       │
│ PRIORITY SUPPORT TEAM            │  [Routing Target]
│ 🚨 ESCALATION REQUIRED ...      │  [If escalated]
├──────────────────────────────────┤
│ INTEL BRIEFING: AGENT GUIDANCE   │
│ ▸ AUTHENTICATION FAILURE         │
│ ● Reset password via email       │
│ ● Check spam folder              │
│ Professional assistance available │
├──────────────────────────────────┤
│ TEXT COMPILER NODE: EMAIL DRAFT  │
│ 📋 COPY  ⬇ DOWNLOAD              │
│ [Email content in monospace]     │
│                                  │
└──────────────────────────────────┘
```

### Cognitive Unit (Right Panel) - Loading State

```
┌──────────────────────────────────┐
│ PROCESSING NEURAL INPUTS         │
│                                  │
│ ████░░░░░░░░░░░░░░░░░░░░░░░░ →  │  [Scanning line animation]
│                                  │
│ ● Analyzing ticket stream...     │  [Status with dot]
│                                  │
│                                  │
└──────────────────────────────────┘
```

### Security Lockdown Screen (Full-screen)

```
┌─────────────────────────────────────────┐
│                                         │
│                                         │
│       🚫 SECURITY VIOLATION:            │
│        PIPELINE ABORTED                 │
│                                         │
│       CREDIBLE THREAT                   │
│                                         │
│       Specific threats of violence      │
│       or harm are not permitted.        │
│                                         │
│          ↻ RESET SYSTEM                │
│                                         │
│                                         │
└─────────────────────────────────────────┘
[Flashing crimson background]
```

---

## Color & Typography

### Font Families

```css
/* Headers, buttons, labels */
font-family: 'JetBrains Mono', 'Courier New', monospace;
font-size: 11-13px;
font-weight: 700;
letter-spacing: 0.8-1px;

/* Body text */
font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
font-size: 12px;
line-height: 1.6-1.8;
```

### Typography Hierarchy

| Element | Size | Weight | Letter-spacing | Font |
|---------|------|--------|-----------------|------|
| Header Title | 13px | 600 | 1px | JetBrains Mono |
| Section Label | 10-11px | 700 | 0.8-1px | JetBrains Mono |
| Metric Value | 18-20px | 700 | 0.5px | JetBrains Mono |
| Body Text | 12px | 400 | 0 | System Sans |
| Code/Pre | 11-12px | 400 | 0 | JetBrains Mono |

### Color References

**Base Colors**
```
Pure Black:        #000000
Very Dark:         #0a0a0a
Dark:              #222222
Medium:            #333333
Text Primary:      #ffffff
Text Secondary:    #dddddd
Text Muted:        #888888
Text Dim:          #666666
```

**Sentiment Accent Colors**
```
Crimson (Negative):   #FF3366 (RGB: 255, 51, 102)
Amber (Anxious):      #FFAA00 (RGB: 255, 170, 0)
Slate (Neutral):      #8892B0 (RGB: 136, 146, 176)
Matrix Green (Pos):   #00FF66 (RGB: 0, 255, 102)
```

**Status Colors**
```
Success:   #00FF66
Alert:     #FF3366
Warning:   #FFAA00
```

---

## Component Showcase

### MetricBox

```jsx
<div className="metric-box" style={{ borderColor: sentimentColor }}>
  <code className="metric-label">SYS.LOG // CATEGORY</code>
  <div className="metric-value" style={{ color: sentimentColor }}>
    Technical Problem
  </div>
</div>
```

**CSS**:
```css
.metric-box {
  border: 1px solid;
  border-radius: 4px;
  padding: 16px;
  background: rgba(0, 0, 0, 0.3);
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.metric-label {
  font-size: 9px;
  color: #666;
  letter-spacing: 0.5px;
  text-transform: uppercase;
}

.metric-value {
  font-family: 'JetBrains Mono', monospace;
  font-size: 18px;
  font-weight: 700;
  letter-spacing: 0.5px;
}
```

### IntelBriefing

```jsx
<div className="intel-briefing">
  <div className="intel-header" style={{ borderBottomColor: sentimentColor }}>
    INTEL BRIEFING: AGENT GUIDANCE
  </div>
  <div className="intel-content">
    <div className="intel-header-line" style={{ color: sentimentColor }}>
      ▸ AUTHENTICATION FAILURE
    </div>
    <div className="intel-bullet">
      <span className="bullet-mark" style={{ color: sentimentColor }}>●</span>
      <span>Reset password via email link</span>
    </div>
    <div className="intel-paragraph">
      Click the link to receive password reset instructions...
    </div>
  </div>
</div>
```

**CSS**:
```css
.intel-briefing {
  border: 1px solid #222;
  border-radius: 4px;
  padding: 16px;
  background: rgba(0, 0, 0, 0.2);
  max-height: 300px;
  overflow-y: auto;
}

.intel-header {
  font-family: 'JetBrains Mono', monospace;
  font-size: 10px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 1px;
  padding-bottom: 12px;
  margin-bottom: 12px;
  border-bottom: 1px solid;
}

.intel-content {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.intel-header-line {
  font-family: 'JetBrains Mono', monospace;
  font-size: 12px;
  font-weight: 600;
  letter-spacing: 0.5px;
  text-transform: uppercase;
  margin-top: 8px;
}

.intel-bullet {
  display: flex;
  gap: 8px;
  align-items: flex-start;
  font-size: 12px;
  line-height: 1.6;
  color: #ddd;
}

.bullet-mark {
  flex-shrink: 0;
  font-weight: 700;
}

.intel-paragraph {
  font-size: 12px;
  line-height: 1.8;
  color: #ccc;
}
```

### ExecuteButton

```jsx
<button
  type="submit"
  disabled={isLoading}
  className="execute-btn"
  style={{ borderColor: isLoading ? '#666' : sentimentColor }}
>
  {isLoading ? '⟳ PROCESSING...' : '► EXECUTE ANALYSIS'}
</button>
```

**CSS**:
```css
.execute-btn {
  background: #ffffff;
  color: #000000;
  border: 2px solid #ffffff;
  padding: 12px 20px;
  border-radius: 4px;
  font-weight: 700;
  font-family: 'JetBrains Mono', monospace;
  font-size: 11px;
  letter-spacing: 0.8px;
  cursor: pointer;
  transition: all 0.2s;
}

.execute-btn:hover:not(:disabled) {
  box-shadow: 0 0 20px rgba(255, 255, 255, 0.4);
  transform: translateY(-1px);
}

.execute-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
```

---

## Interaction Patterns

### 1. Sentiment Update Flow

```
User submits ticket
  ↓
isLoading = true
LoadingScanner appears (green by default)
  ↓
Backend processes
  ↓
Backend returns sentiment
  ↓
setResults(data)
sentimentState updates via useEffect
  ↓
ResultsView renders with sentiment color
All borders, accents, glows now use sentiment color
  ↓
Animation: smooth CSS color transitions (0.2s)
```

### 2. Security Violation Flow

```
User submits ticket with policy violation
  ↓
Backend returns: is_content_block = true, violation_type = "Credible Threat"
  ↓
setContentBlocked() triggers
  ↓
Component tree switches to <SecurityLockdown />
  ↓
Full-screen flashing crimson alert appears
  ↓
User clicks "↻ RESET SYSTEM"
  ↓
contentBlocked = null
  ↓
Back to command center ready for new ticket
```

### 3. Email Copy/Download

```
User clicks "📋 COPY"
  ↓
navigator.clipboard.writeText(emailContent)
  ↓
Button text changes to "✓ COPIED"
  ↓
After 2 seconds: revert to "📋 COPY"

User clicks "⬇ DOWNLOAD"
  ↓
POST to /api/draft-email
  ↓
Receive .eml blob
  ↓
Create download link
  ↓
Trigger download
```

---

## Browser Rendering

### Key CSS Features Used

- **CSS Grid**: Two-column layout
- **Flexbox**: Component alignment
- **CSS Variables**: Sentiment color injection
- **Animations**: Scanning line, pulsing dots, flashing backgrounds
- **Backdrop Filter**: Not used (pure black aesthetic doesn't need it)
- **Transform**: Button lift on hover
- **Box-shadow**: Glow effects on focus

### Performance Optimizations

- Minimal reflows: Layout is fixed grid
- CSS-driven colors: No React re-renders for color changes
- Hardware acceleration: Transform/opacity animations
- Smooth scrolling: Native scrollbar optimization

---

## Accessibility Considerations

- **Contrast Ratio**: 7:1 (white on black) exceeds WCAG AAA
- **Keyboard Navigation**: Tab through buttons, focus visible
- **Focus Indicators**: Default focus rings enhanced
- **Semantic HTML**: Proper form elements, button semantics
- **Screen Readers**: Aria labels on critical interactive elements

---

## 🎓 Copy-Paste Component Examples

### Copy a Metric Box

```jsx
<MetricBox
  label="SYS.LOG // CATEGORY"
  value={data.analysis.category}
  color={sentimentState.color}
/>
```

### Copy a Pipeline Step

```jsx
<Step label="ANALYSIS" done={true} />
```

### Copy an Intel Header

```jsx
<div className="intel-header-line" style={{ color: sentimentState.color }}>
  ▸ STEP TITLE HERE
</div>
```

---

**Document Version**: 1.0  
**Last Updated**: May 27, 2026  
**Status**: Reference Complete
