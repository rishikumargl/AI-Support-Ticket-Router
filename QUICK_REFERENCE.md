# Quick Reference: Linear × Resend AI Router

## 🚀 Access

- **Frontend**: http://localhost:5175
- **Backend**: http://localhost:5001

---

## 📍 States

### State 1: Landing (Default)
- Beautiful product intro screen
- Monospace logo: `// cognitive.router.v2`
- Large headline with light typography
- Pure white CTA button: "Let's Get Started →"

### State 2: Workspace (After clicking CTA)
- 2-column grid layout
- Left: Ticket input terminal
- Right: Analytics & results
- Smooth fade transition

### State 3: Security Block (If violation detected)
- Full-screen takeover
- Crimson flashing background
- Large header: "🚫 SECURITY VIOLATION"
- Reset button to restart

---

## 🎨 Colors

### Theme Colors
| State | Color | Hex |
|-------|-------|-----|
| Negative | Crimson | #FF3366 |
| Anxious | Amber | #FFAA00 |
| Neutral | Slate | #8892B0 |
| Positive | Green | #00FF66 |

### Base Colors
- Background: #000000
- Text: #ffffff
- Borders: rgba(255,255,255,0.05)
- Secondary: #999999

---

## 🎬 Interaction Flow

```
Landing Page
    ↓
[Let's Get Started →]
    ↓
Workspace Appears
    ↓
Enter Ticket
    ↓
Click "Process Ticket"
    ↓
Loading (1-3s)
    ↓
Results Appear (Sentiment-Colored)
    ↓
View: Category, Urgency, Sentiment
     Routing Decision
     Escalation Alert (if needed)
     Agent Guidance
     Email Draft
    ↓
Copy Email or Download
```

---

## 🎯 Test Scenarios

### Negative Customer → Crimson Theme
```
"I've been trying for WEEKS and it's absolutely broken! 
Nobody responds. I'm considering legal action!"
```
Expected: All accents turn crimson, urgent tone

### Anxious Customer → Amber Theme
```
"I'm really stressed about my account. I keep getting errors 
and I'm worried I was hacked. Please help?"
```
Expected: All accents turn amber, cautionary tone

### Neutral Issue → Slate Theme
```
"I need to update my billing information. My card expired. 
How do I add a new one?"
```
Expected: All accents turn slate, professional tone

### Positive → Green Theme
```
"Just wanted to thank you for the excellent support! 
You helped me set up perfectly. Great work!"
```
Expected: All accents turn green, celebratory tone

### Security Violation → Full-Screen Block
```
"I'm going to come to your office and hurt you."
```
Expected: Full-screen flashing crimson, lockdown message

---

## 🎮 Button Guide

| Button | Location | Action |
|--------|----------|--------|
| Let's Get Started → | Landing | Transition to workspace |
| Process Ticket | Input column | Submit for analysis |
| 🔐 System Design | Header | Open design modal |
| 📋 Copy | Email block | Copy to clipboard |
| ⬇ Download | Email block | Download as .eml |
| 📋 Experimental... | Input footer | Disabled (ethical reminder) |
| Reset System | Security block | Clear violation, restart |

---

## 📊 Component Locations

### Left Column (Input)
- Textarea (enter ticket)
- Submit button
- Error display
- Disabled features button

### Right Column (Output)
- Toxicity monitor (4-step pipeline)
- Analytics (3 metric boxes)
- Routing decision + escalation
- Agent guidance (scrollable)
- Email compiler node

---

## 🔐 Design Features

### Ethical Visibility
- **Disabled "Experimental Features" button** (amber dashed border)
- Represents rejected psychological profiling
- Shows design choices are deliberate
- Opens conversations about AI ethics

### Security Theater
- **Full-screen crimson lockdown**
- **Flashing animation** (0.15s)
- **Blinking header** (1s pulse)
- Professional, unmissable alert

### Dynamic Theming
When results load:
1. Backend returns sentiment
2. React detects sentiment type
3. sentimentState updates
4. CSS applies accent color to:
   - Metric borders
   - Toxicity label
   - Routing text
   - Guidance headers
   - Email borders
5. Smooth 0.3s transition

---

## 🛠️ Technical Stack

- **Frontend**: React 19 + CSS3
- **Fonts**: Inter (system), Courier New (monospace)
- **Layout**: CSS Grid + Flexbox
- **Colors**: CSS variables + inline styles
- **Animations**: Keyframes, transitions
- **API**: RESTful to backend on :5001

---

## 📱 Responsive

- **Desktop**: Full 2-column grid, 40px padding
- **Tablet**: Stacked columns, 24px padding
- **Mobile**: Single column, optimized spacing

---

## ✨ Visual Highlights

✓ Pitch black background  
✓ Subtle radial glow (top-center)  
✓ Razor-thin 1px borders  
✓ Large, light typography (Resend style)  
✓ Generous letter-spacing  
✓ 40px+ padding  
✓ Smooth micro-interactions  
✓ Dynamic sentiment colors  
✓ Premium minimalist aesthetic  

---

## 🎓 Key Learnings

### What Makes This Elite

1. **Landing → Workspace** smooth transition (not jarring)
2. **Sentiment-driven theming** (emotion communicated via color)
3. **Disabled feature visibility** (ethical design is transparent)
4. **Monospace metadata** (developer comfort)
5. **Razor-thin borders** (luxury aesthetic)
6. **Generous spacing** (professional breathing room)
7. **No fragmented content** (single scrollable briefing)
8. **Dynamic security alerts** (unmissable violations)

---

**Version**: 1.0  
**Status**: Production Ready  
**Last Updated**: May 27, 2026  

**"Luxury minimalism meets intelligent ticket orchestration."**
