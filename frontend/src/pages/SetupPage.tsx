import { useState } from "react";
import {
  Check,
  Copy,
  KeyRound,
  Terminal,
  ShieldCheck,
  Cpu,
  ExternalLink,
} from "lucide-react";

const commands = ["ollama pull llama3.2", "ollama run llama3.2"];
export default function SetupPage() {
  const [copied, setCopied] = useState(-1);
  const [provider, setProvider] = useState("ollama");
  const [keyName, setKeyName] = useState("My local development key");
  const [generated, setGenerated] = useState(false);
  async function copy(text: string, index: number): Promise<void> {
    try {
      await navigator.clipboard.writeText(text);
      setCopied(index);
      window.setTimeout(() => setCopied(-1), 1800);
    } catch {}
  }
  return (
    <div className="page-content setup-page">
      <div className="page-intro">
        <div className="eyebrow">DEVELOPER QUICKSTART</div>
        <h1>Bring your own model.</h1>
        <p>
          Run models locally with Ollama, or connect a hosted provider. Keep
          credentials on the backend and call models through your own API.
        </p>
      </div>
      <div className="setup-grid">
        <section className="setup-main">
          <div className="setup-card">
            <div className="step-number">01</div>
            <div>
              <h2>Install Ollama</h2>
              <p>
                Ollama lets you download and run supported language models on
                your machine.
              </p>
              <a
                className="text-link"
                href="https://ollama.com/download"
                target="_blank"
                rel="noreferrer"
              >
                Download Ollama <ExternalLink size={14} />
              </a>
            </div>
          </div>
          <div className="setup-card">
            <div className="step-number">02</div>
            <div>
              <h2>Pull and run a model</h2>
              <p>Open your terminal and run these commands:</p>
              {commands.map((c, i) => (
                <div className="code-line" key={c}>
                  <code>{c}</code>
                  <button onClick={() => copy(c, i)} aria-label="Copy command">
                    {copied === i ? <Check size={16} /> : <Copy size={16} />}
                  </button>
                </div>
              ))}
              <small className="hint">
                This is an example local model. Hardware requirements depend on
                the model size.
              </small>
            </div>
          </div>
          <div className="setup-card">
            <div className="step-number">03</div>
            <div>
              <h2>Connect your application</h2>
              <p>
                For local development, your backend can call Ollama's local API.
                Keep the model URL and provider configuration in backend
                environment variables.
              </p>
              <div className="code-line">
                <code>OLLAMA_BASE_URL=http://localhost:11434</code>
                <button
                  onClick={() =>
                    copy("OLLAMA_BASE_URL=http://localhost:11434", 3)
                  }
                >
                  <Copy size={16} />
                </button>
              </div>
              <div className="notice">
                <ShieldCheck size={17} /> Never expose provider API keys in
                React code or browser storage. Store secrets in FastAPI
                environment variables.
              </div>
            </div>
          </div>
        </section>
        <aside className="setup-side">
          <div className="side-card">
            <div className="side-icon">
              <Cpu size={20} />
            </div>
            <h3>Choose a connection</h3>
            <p>Pick the provider you want to configure for this demo.</p>
            <div className="provider-options">
              <button
                className={provider === "ollama" ? "selected" : ""}
                onClick={() => setProvider("ollama")}
              >
                <span>◉</span>
                <div>
                  <strong>Ollama local</strong>
                  <small>Runs on your machine</small>
                </div>
                {provider === "ollama" && <Check size={16} />}
              </button>
              <button
                className={provider === "hosted" ? "selected" : ""}
                onClick={() => setProvider("hosted")}
              >
                <span>☁</span>
                <div>
                  <strong>Hosted API</strong>
                  <small>Provider-managed endpoint</small>
                </div>
                {provider === "hosted" && <Check size={16} />}
              </button>
            </div>
            <div className="provider-note">
              {provider === "ollama"
                ? "Selected: local Ollama runtime. No provider key is needed for a basic local setup."
                : "Selected: hosted provider. Add the secret to your backend .env file, never to the frontend."}
            </div>
          </div>
          <div className="side-card api-key-card">
            <div className="side-icon">
              <KeyRound size={20} />
            </div>
            <h3>API key workspace</h3>
            <p>
              Create a demo label for the API key flow. Real key issuance will
              be implemented securely by FastAPI.
            </p>
            <label>Key name</label>
            <input
              value={keyName}
              onChange={(e) => setKeyName(e.target.value)}
              placeholder="e.g. Local dev key"
            />
            <button
              className="button button-primary full-button"
              onClick={() => setGenerated(true)}
              disabled={!keyName.trim()}
            >
              Create demo key
            </button>
            {generated && (
              <div className="notice">
                <Check size={16} /> Demo request saved in this page only. No
                real secret was generated.
              </div>
            )}
          </div>
        </aside>
      </div>
      <div className="architecture-note">
        <strong>Architecture note</strong>
        <span>
          Browser → FastAPI → model provider (Ollama or hosted API). The browser
          never receives provider secrets.
        </span>
      </div>
    </div>
  );
}
