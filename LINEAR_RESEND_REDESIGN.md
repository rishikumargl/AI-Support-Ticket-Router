# Linear × Resend: AI Support Router Redesign
**Status**: ✅ Complete  
**Date**: May 27, 2026  
**Design Philosophy**: Luxury minimalism meets elite engineering

---

## 🎯 Design Brief

Combine the high-fidelity dark aesthetics of **Linear.app** with the stark, luxurious minimalist typography of **Resend.com** into a sophisticated, multi-state user journey.

---

## 🏗️ Architecture

### State 1: Landing View (Default)

A beautiful product introduction screen that transitions users into the workspace:

```
┌─────────────────────────────────────────────┐
│                                             │
│            // cognitive.router.v2           │
│                                             │
│   Intelligent ticket orchestration.         │
│   Handled at the edge.                      │
│                                             │
│   A brownfield resurrection engineered      │
│   with autonomous LLM-as-a-Judge compliance │
│   filters, semantic routing matrix          │
│   pipelines, and secure real-time           │
│   operational telemetry.                    │
│                                             │
│      [Let's Get Started →]                  │
│                                             │
└─────────────────────────────────────────────┘
```

**Features**:
- Pitch black background with subtle radial glow (top-centered)
- Elegant, large headline (Resend style: light weight, generous tracking)
- Minimal monospace logo text (`// cognitive.router.v2`)
- Pure white CTA button with smooth hover interaction
- Smooth transition to workspace on click

### State 2: Command Workspace (showWorkspace = true)

After clicking "Let's Get Started", the landing fades out and the workspace expands:

```
┌────────────────────────────────────────────────────┐
│ // cognitive.router.v2              🔐 System Design
├────────────────┬────────────────────────────────────┤
│                │                                    │
│  TICKET INPUT  │    COGNITIVE ANALYTICS             │
│                │                                    │
│ [Textarea]     │  ✓ Toxicity Judge [████]          │
│ [Submit]       │  ✓ Analysis      [████]           │
│                │  ✓ Routing       [████]           │
│ [Metrics]      │  ✓ Complete      [████]           │
│                │                                    │
│                │  CATEGORY    URGENCY    SENTIMENT  │
│                │  Technical   High        OVERLOAD   │
│                │                                    │
│                │  ROUTING DECISION: PRIORITY TEAM   │
│                │  🚨 Escalation: Legal mention      │
│                │                                    │
│                │  AGENT GUIDANCE                    │
│                │  ▸ Authentication Failure          │
│                │  ● Reset password via email        │
│                │  ● Check spam folder               │
│                │                                    │
│                │  EMAIL DRAFT [📋 Copy] [⬇ DL]     │
│                │  [Monospace email content...]      │
│                │                                    │
└────────────────┴────────────────────────────────────┘
```

---

## 🎨 Design System

### Color Palette

```
Background:      #000000  (Pure black)
Text Primary:    #ffffff  (Pure white)
Text Secondary:  #999999  (Light gray)
Border:          rgba(255, 255, 255, 0.05)  (Razor-thin transparency)
Glow Accent:     rgba(51, 65, 85, 0.15)    (Subtle charcoal)
```

### Sentiment-Driven Colors

When results load, the sentiment determines accent colors:

```
Negative:       #FF3366  (Crimson - CRITICAL OVERLOAD)
Anxious:        #FFAA00  (Amber - HIGH TENSION)
Neutral:        #8892B0  (Slate - STABLE)
Positive:       #00FF66  (Green - OPTIMAL)
```

These colors accent:
- Metric borders
- Toxicity status label
- Routing target text
- Escalation banner border
- Guidance headers
- Email block border
- Interactive elements

### Typography

**Fonts**:
- Headline: Inter Light (300) with wide letter-spacing
- Body: Inter Regular (400)
- Monospace: Courier New (system labels, code blocks)

**Hierarchy**:
- Huge headlines: 4rem, 300 weight, -0.02em tracking
- Section labels: 12px, 600 weight, 1px letter-spacing (UPPERCASE)
- Values: 20-24px, 600 weight
- Body text: 13-14px, 400 weight, 1.7-1.8 line-height
- Metadata: 11px, 600 weight, 1.5px letter-spacing (UPPERCASE MONOSPACE)

### Minimalist Borders

```
Razor-thin:      1px solid rgba(255, 255, 255, 0.05)
Subtle glow:     radial-gradient at top (dark slate → pure black)
No thick boxes:  Maximum 4px border-radius
Spacing:         40px padding, 24px gaps
```

---

## ✨ Key Features

### Landing View

✓ Elegant product intro screen  
✓ Radial glow effect (top-centered)  
✓ Large, light typography (Resend style)  
✓ Monospace logo text  
✓ Pure white CTA button  
✓ Smooth transition on click  

### Workspace Header

✓ Minimal monospace logo (`// cognitive.router.v2`)  
✓ System Design button (top-right)  
✓ Thin border, subtle background  

### Input Column

✓ Borderless textarea (monospace font)  
✓ Clean submit button (white with shadow)  
✓ Error display (crimson, subtle)  
✓ Disabled "Experimental Features" button (ethical reminder)  

### Output Column

✓ **Toxicity Gatekeeper**: Shows 4-step pipeline with emoji status  
✓ **Analytics Grid**: 3 metric boxes (Category, Urgency, Sentiment)  
✓ **Routing Decision**: Large, sentiment-colored text  
✓ **Escalation Alert**: Red banner with reason and flags  
✓ **Agent Guidance**: Single scrollable container (no fragmentation)  
✓ **Email Draft**: Compiler-style node with Copy/Download  

### Dynamic Theming

When sentiment loads:
- **useEffect** detects sentiment
- **sentimentState** updates
- **CSS variables** apply accent color
- **Smooth transitions** (0.3s) on all elements

### Security Block

If toxicity judge blocks:
- **Full-screen takeover**
- **Flashing crimson background** (animation)
- **Large, blinking header**: "🚫 SECURITY VIOLATION"
- **Professional reproof**: Violation type + message
- **Reset button**: Clear and restart

### Design Refusal Modal

Documents why psychological profiling was rejected:
- Three critical risks explained
- Features implemented instead
- Professional, centered layout
- Razor-thin borders
- Luxury typography

---

## 📊 Component Structure

```
App (root)
├── LandingView (default)
│   └── showWorkspace = false
│       ├── Logo
│       ├── Headline (Resend style)
│       ├── Description
│       └── CTA Button
│
├── Workspace (main layout)
│   └── showWorkspace = true
│       ├── WorkspaceHeader
│       │   ├── Logo
│       │   └── System Design Button
│       │
│       └── WorkspaceGrid (2-column)
│           ├── InputColumn
│           │   ├── InputHeader
│           │   ├── Textarea
│           │   ├── SubmitButton
│           │   ├── ErrorDisplay (if needed)
│           │   └── QuarantineButton
│           │
│           └── OutputColumn
│               ├── ToxicityMonitor (if results)
│               ├── AnalyticsGrid (3 metrics)
│               ├── RoutingBlock
│               ├── GuidanceContent
│               ├── EmailDraft
│               ├── LoadingState (if loading)
│               └── EmptyState (if no results)
│
├── SecurityBlockView (if blocked)
│   ├── Header
│   ├── Content
│   └── Reset Button
│
└── DesignRefusalModal (if triggered)
    ├── Header
    ├── Sections (risks, features)
    └── Footer
```

---

## 🎬 User Flows

### Flow 1: First Visit

```
1. User lands → Sees beautiful landing view
2. Reads headline + description
3. Clicks "Let's Get Started →"
4. Landing fades → Workspace slides in
5. Input field ready for ticket entry
```

### Flow 2: Processing Ticket

```
1. User enters ticket text
2. Clicks "Process Ticket"
3. Loading spinner appears
4. Backend analyzes ticket
5. Sentiment detected
6. Results render with sentiment color theme
7. All accents glow with sentiment color
```

### Flow 3: Security Violation

```
1. User submits violating ticket
2. Toxicity judge detects violation
3. Full-screen crimson lockdown appears
4. Flashing header: "🚫 SECURITY VIOLATION"
5. User clicks "Reset System"
6. Returns to workspace, ready for new ticket
```

### Flow 4: View Design Decisions

```
1. User clicks "🔐 System Design" (header)
2. Modal opens explaining ethical choices
3. Three risks documented
4. Implemented features listed
5. User clicks ✕ to close
6. Back to workspace
```

---

## 🚀 Deployment Status

### Live Services
- ✅ **Backend**: http://localhost:5001 (Flask, fully operational)
- ✅ **Frontend**: http://localhost:5175 (React/Vite, hot-reload enabled)

### All Features Working
- ✅ Landing → Workspace transition
- ✅ Ticket processing
- ✅ Sentiment detection & dynamic coloring
- ✅ Analytics display
- ✅ Email compiler with copy/download
- ✅ Security violations (full-screen block)
- ✅ Design Refusal modal
- ✅ Responsive layout (desktop/tablet/mobile)

---

## 📐 Responsive Breakpoints

### Desktop (1024px+)
- Full two-column grid (50/50)
- 40px padding and gaps
- All visual effects enabled

### Tablet (768-1024px)
- Columns reflow to 1 + 1
- 24px padding
- Analytics grid: 2 columns

### Mobile (<768px)
- Single column layout
- Stacked sections
- Optimized typography and spacing
- Touch-friendly buttons

---

## ✅ Checklist: Requirements Met

- ✅ **Linear Aesthetic**: Razor-thin borders, pitch black, minimal design
- ✅ **Resend Typography**: Luxury, light weight, generous tracking
- ✅ **Radial Glow**: Subtle top-centered accent
- ✅ **Landing View**: Beautiful product intro with smooth transition
- ✅ **Workspace Command**: 2-column layout with premium styling
- ✅ **Toxicity Gatekeeper**: Visible at top of output column
- ✅ **Analytics Counters**: Grid display with Resend-style labels
- ✅ **Agent Guidance**: Single scrollable container (no fragmentation)
- ✅ **Email Compiler**: Copy and download functionality
- ✅ **Sentiment Dynamics**: Real-time color theming based on emotion
- ✅ **Security Block**: Full-screen crimson alert for violations
- ✅ **Design Refusal Modal**: Documents ethical decisions
- ✅ **All Backend Hooks**: API integration fully preserved
- ✅ **Toxicity Filtering**: LLM-as-a-Judge system operational
- ✅ **Analytics Tracking**: Complete and functional

---

## 🎓 Technical Details

### React State Management
- `showWorkspace`: Controls landing ↔ workspace transition
- `sentimentState`: Tracks current sentiment + color
- `results`: Stores API response
- `contentBlocked`: Triggers security block view
- `showDesignRefusal`: Opens ethical decisions modal

### CSS Features Used
- **Grid**: Two-column workspace layout
- **Flexbox**: Component alignment
- **CSS Variables**: Sentiment color injection
- **Animations**: Transitions, spinners, flashing
- **Gradients**: Radial glow, backgrounds
- **Filters**: Backdrop blur (minimal use)
- **Opacity**: Subtle borders and text

### Performance
- Minimal reflows: Fixed grid layout
- CSS-driven theming: No React re-renders for colors
- Smooth animations: Hardware acceleration
- Fast transitions: 0.2-0.3s smoothness

---

## 🏆 Design Philosophy

**Linear × Resend** = **Luxury Minimalism**

- Pitch black background with subtle warmth
- Razor-thin borders (don't exist until you look close)
- Typography that whispers, not shouts
- Plenty of breathing room (40px+ padding)
- Elite, professional aesthetic
- Emotion-driven dynamic theming
- Security-forward (visible, unclickable design reminders)
- Ethical transparency (design refusal modal)

---

**Result**: A world-class, sophisticated AI support router interface that combines technical excellence with human-centered design. Every pixel serves a purpose.

**Status**: Production-ready. Ship with confidence.
