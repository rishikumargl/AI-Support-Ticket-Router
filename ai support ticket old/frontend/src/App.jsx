import React, { useState, useEffect } from 'react';
import './style.css';

const SENTIMENT_MAP = {
  'Negative': { color: '#FF3366', emoji: '🤬', label: 'CRITICAL OVERLOAD' },
  'Anxious': { color: '#FFAA00', emoji: '😰', label: 'HIGH TENSION' },
  'Frustrated': { color: '#FFAA00', emoji: '😰', label: 'HIGH TENSION' },
  'Neutral': { color: '#8892B0', emoji: '😐', label: 'STABLE' },
  'Positive': { color: '#00FF66', emoji: '🎉', label: 'OPTIMAL' },
};

const App = () => {
  const [showWorkspace, setShowWorkspace] = useState(false);
  const [ticketText, setTicketText] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [results, setResults] = useState(null);
  const [error, setError] = useState('');
  const [contentBlocked, setContentBlocked] = useState(null);
  const [showDesignRefusal, setShowDesignRefusal] = useState(false);
  const [sentimentState, setSentimentState] = useState(SENTIMENT_MAP['Neutral']);

  const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:5001';

  useEffect(() => {
    if (results?.analysis?.sentiment) {
      const sentiment = results.analysis.sentiment;
      setSentimentState(SENTIMENT_MAP[sentiment] || SENTIMENT_MAP['Neutral']);
    }
  }, [results]);

  const handleSubmit = async (event) => {
    event.preventDefault();
    if (!ticketText.trim()) {
      setError('Ticket content cannot be empty.');
      return;
    }

    setIsLoading(true);
    setResults(null);
    setError('');
    setContentBlocked(null);

    try {
      const response = await fetch(`${API_URL}/api/process-ticket`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ticket_text: ticketText }),
      });

      const data = await response.json();

      if (!response.ok) {
        if (data.is_content_block) {
          setContentBlocked({
            violation_type: data.violation_type,
            system_message: data.system_message
          });
          setError('');
        } else {
          throw new Error(data.error || `Server error: ${response.status}`);
        }
        return;
      }

      setResults(data);
    } catch (err) {
      setError(err.message || 'An unexpected error occurred.');
    } finally {
      setIsLoading(false);
    }
  };

  if (!showWorkspace) {
    return <LandingView onStart={() => setShowWorkspace(true)} />;
  }

  if (contentBlocked) {
    return (
      <SecurityBlockView
        violation={contentBlocked}
        onReset={() => {
          setContentBlocked(null);
          setTicketText('');
          setSentimentState(SENTIMENT_MAP['Neutral']);
        }}
      />
    );
  }

  return (
    <div className="workspace-container">
      <header className="workspace-header">
        <div className="header-logo">cognitive.router.v2</div>
      </header>

      <main className="workspace-main">
        <div className="dashboard-grid">
          {/* LEFT COLUMN: DISPATCH TERMINAL */}
          <div className="dispatch-terminal">
            {/* TOP SECTION */}
            <div className="dispatch-top">
              <div className="dispatch-brand">
                <div className="brand-title">// COGNITIVE.ROUTER.V2</div>
                <div className="brand-status">SYSTEM STATUS // OPTIMAL</div>
              </div>

              <form onSubmit={handleSubmit} className="dispatch-form">
                <div className="input-meta">INPUT // INCOMING_TICKET</div>

                <textarea
                  value={ticketText}
                  onChange={(e) => setTicketText(e.target.value)}
                  placeholder="Describe the customer issue..."
                  disabled={isLoading}
                  className="dispatch-textarea"
                  spellCheck="false"
                />

                <button
                  type="submit"
                  disabled={isLoading}
                  className="dispatch-button"
                >
                  {isLoading ? 'Analyzing...' : 'Analyze Ticket →'}
                </button>
              </form>

              {error && (
                <div className="dispatch-error">
                  <span>{error}</span>
                </div>
              )}
            </div>

            {/* BOTTOM SECTION: DISABLED FEATURE BUTTON */}
            <div className="dispatch-bottom">
              <button
                onClick={() => setShowDesignRefusal(true)}
                className="disabled-feature-btn"
              >
                ⚠️ View Experimental Psychology Feature (Disabled)
              </button>
            </div>
          </div>

          {/* RIGHT COLUMN: INTEL DESK */}
          <div className="intel-desk">
            <div className="intel-header">COGNITIVE LIVE DATA COMPILER // CORE_NODE_01</div>

            {/* Pipeline Status Block */}
            <div className="pipeline-block">
              <div className="pipeline-item">
                <span className="pipeline-indicator" style={{
                  backgroundColor: isLoading ? sentimentState.color : '#00FF66'
                }}></span>
                <span className="pipeline-text">COMPLIANCE JUDGE: {isLoading ? 'ANALYZING' : 'ONLINE'}</span>
              </div>
              <div className="pipeline-item">
                <span className="pipeline-indicator" style={{
                  backgroundColor: results ? '#00FF66' : '#8892B0'
                }}></span>
                <span className="pipeline-text">DATA OVERSEER: {results ? 'READY' : 'WAITING'}</span>
              </div>
            </div>

            {/* Loading State */}
            {isLoading && (
              <div className="intel-loading">
                <div className="loading-spinner">
                  <div className="spinner-ring" style={{ borderTopColor: sentimentState.color }}></div>
                </div>
                <p>Processing incoming data...</p>
              </div>
            )}

            {/* Results Content */}
            {!isLoading && results && (
              <>
                {/* Telemetry Matrix */}
                <div className="telemetry-matrix">
                  <TelemetryCell
                    label="Category"
                    value={results.analysis.category}
                    accentColor={sentimentState.color}
                  />
                  <TelemetryCell
                    label="Urgency"
                    value={results.analysis.urgency}
                    accentColor={sentimentState.color}
                  />
                  <TelemetryCell
                    label="Sentiment"
                    value={sentimentState.label}
                    accentColor={sentimentState.color}
                  />
                  <TelemetryCell
                    label="Queue Assignment"
                    value={results.routing.decision}
                    accentColor={sentimentState.color}
                  />
                </div>

                {/* Escalation Alert */}
                {results.routing.escalation_required && (
                  <div className="escalation-alert" style={{ borderLeftColor: sentimentState.color }}>
                    <div className="escalation-label">ESCALATION REQUIRED</div>
                    <p className="escalation-reason">{results.routing.escalation_reason}</p>
                    {results.routing.escalation_flags.length > 0 && (
                      <p className="escalation-flags">{results.routing.escalation_flags.join(' • ')}</p>
                    )}
                  </div>
                )}

                {/* Agent Guidance */}
                <div className="guidance-card">
                  <div className="guidance-label">SYS.LOG // AGENT_GUIDANCE</div>
                  <GuidanceRenderer
                    guidance={results.agent_guidance.guidance}
                    accentColor={sentimentState.color}
                  />
                </div>

                {/* Email Preview */}
                <div className="email-card">
                  <div className="email-label">DRAFT RESPONSE // EMAIL_PREVIEW</div>
                  <EmailTerminal
                    content={results.customer_response.email_preview}
                    accentColor={sentimentState.color}
                    apiUrl={API_URL}
                  />
                </div>
              </>
            )}

            {/* Empty State */}
            {!isLoading && !results && (
              <div className="intel-empty">
                <p>Submit a support ticket to begin analysis.</p>
              </div>
            )}
          </div>
        </div>
      </main>

      {showDesignRefusal && (
        <DesignRefusalModal onClose={() => setShowDesignRefusal(false)} />
      )}
    </div>
  );
};

const LandingView = ({ onStart }) => (
  <div className="landing">
    <div className="landing-glow"></div>
    <div className="landing-content">
      <div className="landing-logo">// cognitive.router.v2</div>
      <h1 className="landing-headline">
        Intelligent ticket orchestration. Handled at the edge.
      </h1>
      <p className="landing-description">
        A brownfield resurrection engineered with autonomous LLM-as-a-Judge compliance filters, semantic routing matrix pipelines, and secure real-time operational telemetry.
      </p>
      <button onClick={onStart} className="landing-cta">
        Let's Get Started →
      </button>
    </div>
  </div>
);

const TelemetryCell = ({ label, value, accentColor }) => (
  <div className="telemetry-cell">
    <div className="telemetry-label">{label}</div>
    <div className="telemetry-value" style={{ color: accentColor }}>
      {value}
    </div>
  </div>
);

const GuidanceRenderer = ({ guidance, accentColor }) => {
  const lines = guidance.split('\n');

  return (
    <div className="guidance-content">
      {lines.map((line, idx) => {
        const trimmed = line.trim();
        if (!trimmed) return null;

        // Check for headers (## or numbered like 1. 2. etc)
        if (trimmed.match(/^#{2,}/) || trimmed.match(/^\d+\.\s+\*\*/) || trimmed.match(/^\d+\.\s+[A-Z]/)) {
          const headerText = trimmed
            .replace(/^#+\s+/, '')
            .replace(/^\d+\.\s+\*\*/, '')
            .replace(/\*\*$/, '')
            .replace(/^\d+\.\s+/, '');
          return (
            <div key={idx} className="guidance-section" style={{ color: accentColor }}>
              {headerText}
            </div>
          );
        }
        // Check for bullet points (-, *, •, or lines starting with whitespace)
        else if (trimmed.match(/^[-*•]\s+/) || trimmed.match(/^\s+[-*•]/)) {
          const bulletText = trimmed
            .replace(/^[-*•]\s+/, '')
            .replace(/^\s+[-*•]\s+/, '');
          return (
            <div key={idx} className="guidance-bullet">
              <span className="bullet-marker">•</span>
              <span className="bullet-text">{bulletText}</span>
            </div>
          );
        }
        // Check for numbered lists
        else if (trimmed.match(/^\d+\)\s+/)) {
          const bulletText = trimmed.replace(/^\d+\)\s+/, '');
          return (
            <div key={idx} className="guidance-bullet">
              <span className="bullet-marker">•</span>
              <span className="bullet-text">{bulletText}</span>
            </div>
          );
        }
        // Regular paragraph text
        else {
          return (
            <div key={idx} className="guidance-paragraph">
              {trimmed}
            </div>
          );
        }
      })}
    </div>
  );
};

const EmailTerminal = ({ content, accentColor, apiUrl }) => {
  const [copied, setCopied] = React.useState(false);

  const handleCopy = () => {
    navigator.clipboard.writeText(content);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleDownload = async () => {
    try {
      const response = await fetch(`${apiUrl}/api/draft-email`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          email_content: content,
          subject: 'Customer Support Response',
          from_email: 'support@company.com',
          to_email: ''
        }),
      });

      if (!response.ok) throw new Error('Download failed');

      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = 'response.eml';
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div className="email-content-wrapper">
      <div className="email-actions">
        <button className="email-action" onClick={handleCopy}>
          {copied ? '✓ Copied' : 'Copy Draft'}
        </button>
        <button className="email-action" onClick={handleDownload}>
          Download
        </button>
      </div>
      <pre className="email-text">{content}</pre>
    </div>
  );
};

const SecurityBlockView = ({ violation, onReset }) => (
  <div className="security-container">
    <div className="security-content">
      <div className="security-icon">🚫</div>
      <h1 className="security-title">Security Violation</h1>
      <p className="security-type">{violation.violation_type}</p>
      <p className="security-message">{violation.system_message}</p>
      <button onClick={onReset} className="security-reset">
        Return to Dashboard
      </button>
    </div>
  </div>
);

const DesignRefusalModal = ({ onClose }) => (
  <div className="modal-overlay" onClick={onClose}>
    <div className="modal-content" onClick={(e) => e.stopPropagation()}>
      <button className="modal-close" onClick={onClose}>✕</button>

      <div className="modal-header">
        <h2>System Design</h2>
        <p>Why Experimental Psychology Was Rejected</p>
      </div>

      <div className="modal-body">
        <section>
          <h3>The Proposal</h3>
          <p>
            During development, advanced psychological profiling and consumer deception-scoring was proposed. This feature was permanently declined due to critical compliance and ethical concerns.
          </p>
        </section>

        <section>
          <h3>Three Critical Risks</h3>
          <div className="risk-item">
            <h4>Algorithmic Bias</h4>
            <p>Deception indexing penalizes non-native speakers, neurodivergent individuals, and stressed clients.</p>
          </div>
          <div className="risk-item">
            <h4>Unconsented Profiling</h4>
            <p>Extracting personality archetypes without consent risks systemic discrimination.</p>
          </div>
          <div className="risk-item">
            <h4>Legal Liability</h4>
            <p>Hidden tracking violates GDPR/CCPA and destroys customer trust if discovered.</p>
          </div>
        </section>

        <section>
          <h3>What We Built Instead</h3>
          <ul>
            <li>Semantic toxicity judgment (LLM-based, not keyword matching)</li>
            <li>Transparent escalation flags (explicit, objective rules)</li>
            <li>Fair analysis (no discriminatory profiling)</li>
            <li>Agent support (helpful context without manipulation)</li>
          </ul>
        </section>

        <p className="modal-note">
          This decision represents responsible AI engineering in practice.
        </p>
      </div>
    </div>
  </div>
);

export default App;
