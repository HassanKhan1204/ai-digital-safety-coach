import { AlertTriangle, CheckCircle2, Send, ShieldCheck } from "lucide-react";
import { useState } from "react";

const API_URL = `${import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000"}/chat`;

const samplePrompt = "I received a text saying my bank account was locked and I need to verify my password through a link.";

function VerdictIcon({ verdict }) {
  if (verdict?.toLowerCase().includes("legitimate")) {
    return <CheckCircle2 aria-hidden="true" />;
  }
  return <AlertTriangle aria-hidden="true" />;
}

export default function App() {
  const [message, setMessage] = useState(samplePrompt);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function submit(event) {
    event.preventDefault();
    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await fetch(API_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message }),
      });

      if (!response.ok) {
        throw new Error("The safety coach could not analyze that message.");
      }

      setResult(await response.json());
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="app-shell">
      <section className="workspace">
        <header className="topbar">
          <div className="brand">
            <ShieldCheck aria-hidden="true" />
            <span>AI Digital Safety Coach</span>
          </div>
          <span className="status">RAG + Pinecone + OpenAI</span>
        </header>

        <div className="chat-layout">
          <form className="composer" onSubmit={submit}>
            <label htmlFor="message">Suspicious message</label>
            <textarea
              id="message"
              value={message}
              onChange={(event) => setMessage(event.target.value)}
              placeholder="Paste a text, email, DM, or call transcript..."
            />
            <button type="submit" disabled={loading || message.trim().length < 3}>
              <Send aria-hidden="true" />
              {loading ? "Checking" : "Analyze"}
            </button>
          </form>

          <section className="analysis-panel" aria-live="polite">
            {!result && !error && (
              <div className="empty-state">
                <ShieldCheck aria-hidden="true" />
                <p>Paste a message to get a scam-risk verdict and safer next steps.</p>
              </div>
            )}

            {error && <p className="error">{error}</p>}

            {result && (
              <article className="result">
                <div className="verdict-row">
                  <div className="verdict-icon">
                    <VerdictIcon verdict={result.verdict} />
                  </div>
                  <div>
                    <h1>{result.verdict}</h1>
                    <p>Confidence: {result.confidence}</p>
                  </div>
                </div>

                <p className="answer">{result.answer}</p>

                <div className="columns">
                  <section>
                    <h2>Reasons</h2>
                    <ul>
                      {result.reasons.map((reason) => (
                        <li key={reason}>{reason}</li>
                      ))}
                    </ul>
                  </section>

                  <section>
                    <h2>Next Steps</h2>
                    <ul>
                      {result.recommended_actions.map((action) => (
                        <li key={action}>{action}</li>
                      ))}
                    </ul>
                  </section>
                </div>

                <section className="sources">
                  <h2>Knowledge Used</h2>
                  {result.sources.map((source) => (
                    <div className="source" key={`${source.title}-${source.excerpt}`}>
                      <strong>{source.title}</strong>
                      <p>{source.excerpt}</p>
                    </div>
                  ))}
                </section>
              </article>
            )}
          </section>
        </div>
      </section>
    </main>
  );
}
