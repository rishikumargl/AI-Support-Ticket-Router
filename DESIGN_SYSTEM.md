# Design System - AI Support Ticket Router (Cred Aesthetic)

## Color Palette

### Primary Colors
```
--bg-primary:        #000000  (Pure Black)
--bg-secondary:      rgba(18, 18, 18, 0.8)  (Charcoal Glassmorphism)
--border-color:      rgba(255, 255, 255, 0.05)  (Subtle White Overlay)
--text-primary:      #ffffff  (Pure White)
--text-secondary:    rgba(255, 255, 255, 0.7)  (70% White)
--text-muted:        rgba(255, 255, 255, 0.4)  (40% White)
```

### Accent Colors
```
--accent-cyan:       #00f2ff  (Neon Cyan - Primary Actions)
--accent-crimson:    #ff0055  (High-Glow Red - Escalation/Security)
--accent-amber:      #ffb000  (Warm Amber - System Override)
```

### Glassmorphism
```
--backdrop-blur:     20px
--bg-secondary:      rgba(18, 18, 18, 0.8) with backdrop-filter: blur(20px)
```

---

## Typography

### Font Stack
```css
font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', sans-serif;
```

### Heading Styles
| Element | Size | Weight | Letter-Spacing |
|---------|------|--------|-----------------|
| h1 | 2rem | 400 | 2px |
| h2 | 1.75rem | 400 | 1px |
| h3 | 1.25rem | 400 | 0.8px |
| h4 | inherit | 400 | inherit |

### Body Text
```css
font-size: 14px;
line-height: 1.6;
color: var(--text-secondary);
```

---

## Spacing System

### Padding & Margins
```
Gap Unit: 8px (base)
--padding-sm: 12px
--padding-md: 16px
--padding-lg: 20px
--padding-xl: 24px
--padding-2xl: 32px
--padding-3xl: 40px
```

### Component Padding
| Component | Padding |
|-----------|---------|
| Input Panel (Sidebar) | 32px |
| Intelligence Panel | 40px |
| Cards (.result-section) | 32px |
| Guidance Container | 24px |
| Modal Content | 40px |

---

## Border Radius

```css
--border-radius: 12px
```

Applied to: All cards, buttons, inputs, modals, containers

---

## Shadow & Depth

### Backdrop Blur
```css
backdrop-filter: blur(20px);
```

### Box Shadows

**Standard Card Shadow**
```css
border: 1px solid rgba(255, 255, 255, 0.05);
backdrop-filter: blur(20px);
```

**Button Hover Shadow (Cyan)**
```css
box-shadow: 0 12px 40px rgba(0, 242, 255, 0.35);
```

**Button Hover Shadow (Amber)**
```css
box-shadow: 0 4px 16px rgba(255, 176, 0, 0.15);
```

**Escalation Glow**
```css
box-shadow: 0 0 20px rgba(255, 0, 85, 0.2);  /* Animated */
```

---

## Animations

### Transition
```css
--transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
```

### Spinner
```css
@keyframes spinnerRotate {
  to { transform: rotate(360deg); }
}
animation: spinnerRotate 1s linear infinite;
```

### Escalation Glow
```css
@keyframes escalationGlow {
  0%, 100% { box-shadow: 0 0 0 0 rgba(255, 0, 85, 0.3); }
  50% { box-shadow: 0 0 20px rgba(255, 0, 85, 0.2); }
}
animation: escalationGlow 2s infinite;
```

### Security Pulse
```css
@keyframes securityPulse {
  0%, 100% { box-shadow: 0 0 0 0 rgba(255, 0, 85, 0.3); }
  50% { box-shadow: 0 0 0 12px rgba(255, 0, 85, 0); }
}
animation: securityPulse 2s infinite;
```

---

## Button Styles

### Primary Button (Process/Execute)
```css
background: linear-gradient(135deg, #00f2ff 0%, rgba(0, 242, 255, 0.8) 100%);
color: #000000;
padding: 14px 24px;
border-radius: 12px;
font-weight: 600;
text-transform: uppercase;
letter-spacing: 0.5px;
box-shadow: 0 8px 32px rgba(0, 242, 255, 0.2);
```

Hover: `box-shadow: 0 12px 40px rgba(0, 242, 255, 0.35);` + `transform: translateY(-2px);`

### Secondary Button (Analytics)
```css
background: rgba(0, 242, 255, 0.1);
border: 1px solid #00f2ff;
color: #00f2ff;
padding: 12px 16px;
text-transform: uppercase;
letter-spacing: 0.8px;
```

Hover: `background: rgba(0, 242, 255, 0.2);` + `box-shadow: 0 4px 16px rgba(0, 242, 255, 0.15);`

### System Override Button (Design Refusal)
```css
background: rgba(255, 176, 0, 0.1);
border: 1.5px solid #ffb000;
color: #ffb000;
padding: 12px 16px;
text-transform: uppercase;
letter-spacing: 0.8px;
```

Hover: `background: rgba(255, 176, 0, 0.15);` + `box-shadow: 0 4px 16px rgba(255, 176, 0, 0.15);`

---

## Input Styles

### Ticket Input (Textarea)
```css
background: rgba(30, 30, 30, 0.5);
border: 1px solid rgba(255, 255, 255, 0.05);
border-radius: 12px;
padding: 16px;
color: #ffffff;
font-family: 'Courier New', monospace;
font-size: 13px;
```

Focus: 
```css
border-color: #00f2ff;
background: rgba(0, 242, 255, 0.03);
box-shadow: 0 0 20px rgba(0, 242, 255, 0.1);
```

---

## Card Styles

### Standard Card Container
```css
background: rgba(18, 18, 18, 0.8);
border: 1px solid rgba(255, 255, 255, 0.05);
border-radius: 12px;
padding: 32px;
backdrop-filter: blur(20px);
```

### Guidance Premium Container
```css
background: rgba(0, 0, 0, 0.3);
border: 1px solid rgba(0, 242, 255, 0.1);
border-radius: 12px;
padding: 24px;
gap: 16px;
```

### Analysis Metric Card
```css
background: rgba(0, 242, 255, 0.05);
border: 1px solid rgba(0, 242, 255, 0.15);
border-radius: 12px;
padding: 20px;
text-align: center;
```

### Escalation Alert
```css
background: rgba(255, 0, 85, 0.08);
border: 1.5px solid #ff0055;
border-radius: 12px;
padding: 20px;
animation: escalationGlow 2s infinite;
```

---

## Layout Breakpoints

```css
/* Desktop */
@media (min-width: 1025px) {
  .split-layout {
    grid-template-columns: 380px 1fr;
  }
}

/* Tablet */
@media (max-width: 1024px) {
  .split-layout {
    grid-template-columns: 320px 1fr;
  }
}

/* Mobile */
@media (max-width: 768px) {
  .split-layout {
    grid-template-columns: 1fr;
    grid-template-rows: auto 1fr;
  }
  
  .input-panel {
    max-height: 50vh;
    border-right: none;
    border-bottom: 1px solid var(--border-color);
  }
  
  .intelligence-panel {
    max-height: 50vh;
  }
}
```

---

## Scrollbar Styling

```css
::-webkit-scrollbar {
    width: 8px;
}

::-webkit-scrollbar-track {
    background: rgba(0, 0, 0, 0.3);
}

::-webkit-scrollbar-thumb {
    background: rgba(0, 242, 255, 0.3);
    border-radius: 4px;
}

::-webkit-scrollbar-thumb:hover {
    background: rgba(0, 242, 255, 0.5);
}
```

---

## Design Tokens Summary

| Category | Token | Value |
|----------|-------|-------|
| Primary BG | #000000 | Pure Black |
| Secondary BG | rgba(18, 18, 18, 0.8) | Charcoal Glass |
| Primary Text | #ffffff | Pure White |
| Secondary Text | rgba(255, 255, 255, 0.7) | 70% White |
| Primary Accent | #00f2ff | Neon Cyan |
| Alert Accent | #ff0055 | Crimson Red |
| Override Accent | #ffb000 | Amber |
| Border | rgba(255, 255, 255, 0.05) | 5% White |
| Blur Intensity | 20px | Standard |
| Border Radius | 12px | Standard |
| Transition | cubic-bezier(0.4, 0, 0.2, 1) | easeOutQuad |

---

## Usage Examples

### Creating a New Card Component
```jsx
<div className="analysis-section">
  <h3>New Section Title</h3>
  {/* Content goes here */}
</div>
```

CSS Applied:
```css
background: rgba(18, 18, 18, 0.8);
border: 1px solid rgba(255, 255, 255, 0.05);
border-radius: 12px;
padding: 32px;
backdrop-filter: blur(20px);
```

### Creating an Alert
```jsx
<div className="escalation-alert">
  <div className="escalation-header">🚨 Alert Title</div>
  <p>Alert message content</p>
</div>
```

CSS Applied:
```css
background: rgba(255, 0, 85, 0.08);
border: 1.5px solid #ff0055;
animation: escalationGlow 2s infinite;
```

---

## Philosophy

This design system represents **Cred fintech aesthetic**:
- **Minimalist**: Only essential elements
- **High-contrast**: Black + bright accents = readability
- **Premium**: Glassmorphism, generous spacing, smooth animations
- **Professional**: Uppercase labels, wide letter-spacing, thin typography
- **Accessible**: High contrast ratios, clear hierarchy, responsive

Every color, spacing value, and animation was chosen to create a cohesive, elite fintech command center aesthetic.
