import { useEffect, useRef, useState } from "react";
import type { FormEvent } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import type { ChatMessage, EscalationRecord } from "../types/chat";
import { sendChatMessage, getEscalation } from "../services/chatApi";
import EscalationCard from "./EscalationCard";
import "./ChatWidget.scss";
interface Props {
  sessionId: string;
  onCartChanged?: () => void | Promise<unknown>;
}
const welcome: ChatMessage = {
  id: "welcome",
  role: "assistant",
  content:
    "Hello! I'm your ModelBay AI assistant. I can help you discover AI models, manage your cart and answer technical questions.",
};
export default function ChatWidget({ sessionId, onCartChanged }: Props) {
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState<ChatMessage[]>([welcome]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [escalations, setEscalations] = useState<
    Record<string, EscalationRecord>
  >({});
  const bottom = useRef<HTMLDivElement>(null);
  const busy = useRef(false);
  const nextId = useRef(0);
  useEffect(() => {
    if (isOpen) bottom.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading, escalations, isOpen]);
  function addMessage(role: ChatMessage["role"], content: string) {
    const id = `message-${++nextId.current}`;
    setMessages((previous) => [...previous, { id, role, content }]);
  }
  function updateEscalation(record: EscalationRecord) {
    setEscalations((previous) => ({
      ...previous,
      [record.escalation_id]: record,
    }));
  }
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const message = input.trim();
    if (!message || busy.current || !sessionId) return;
    busy.current = true;
    setLoading(true);
    setInput("");
    addMessage("user", message);
    try {
      const response = await sendChatMessage(message, sessionId);
      addMessage("assistant", response.message);
      const results = await Promise.allSettled(
        (response.pending_escalations || []).map((id) =>
          getEscalation(id, sessionId),
        ),
      );
      results.forEach((result) => {
        if (result.status === "fulfilled") updateEscalation(result.value);
      });
      if (results.some((result) => result.status === "rejected"))
        addMessage(
          "assistant",
          "Some support request details could not be loaded.",
        );
    } catch (err) {
      addMessage(
        "assistant",
        `Unable to complete the request. ${err instanceof Error ? err.message : ""} Verify your cart or support request before retrying.`,
      );
    } finally {
      try {
        await onCartChanged?.();
      } catch {
        addMessage(
          "assistant",
          "Your cart could not be refreshed. Please refresh the page to verify its contents.",
        );
      }
      busy.current = false;
      setLoading(false);
    }
  }
  return (
    <div className="modelbay-chat">
      {!isOpen ? (
        <button
          type="button"
          className="chat-launcher"
          aria-label="Open ModelBay assistant"
          onClick={() => setIsOpen(true)}
        >
          💬
        </button>
      ) : (
        <section className="chat-window" aria-label="ModelBay AI assistant">
          <header className="chat-header">
            <div>
              <h3>ModelBay AI Assistant</h3>
              <span>Product &amp; technical support</span>
            </div>
            <button
              type="button"
              aria-label="Close chat"
              onClick={() => setIsOpen(false)}
            >
              ×
            </button>
          </header>
          <div className="chat-messages" aria-live="polite">
            {messages.map((message) => (
              <div key={message.id} className={`chat-message ${message.role}`}>
                {message.role === "assistant" ? (
                  <ReactMarkdown
                    remarkPlugins={[remarkGfm]}
                    skipHtml
                    components={{ img: () => null }}
                  >
                    {message.content}
                  </ReactMarkdown>
                ) : (
                  <p>{message.content}</p>
                )}
              </div>
            ))}
            {Object.values(escalations).map((record) => (
              <EscalationCard
                key={record.escalation_id}
                escalation={record}
                sessionId={sessionId}
                onUpdate={updateEscalation}
                disabled={loading}
              />
            ))}
            {loading && (
              <div className="chat-message assistant" role="status">
                <div className="chat-thinking">
                  <span />
                  <span />
                  <span />
                </div>
                <small>ModelBay is processing your request...</small>
              </div>
            )}
            <div ref={bottom} />
          </div>
          <form className="chat-input" onSubmit={submit}>
            <input
              value={input}
              onChange={(event) => setInput(event.target.value)}
              placeholder="Ask ModelBay..."
              maxLength={4000}
              aria-label="Chat message"
              disabled={loading || !sessionId}
            />
            <button
              type="submit"
              disabled={loading || !input.trim() || !sessionId}
            >
              Send
            </button>
          </form>
          <footer className="chat-footer">
            AI-powered shopping and support
          </footer>
        </section>
      )}
    </div>
  );
}
