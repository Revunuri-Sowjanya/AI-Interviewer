import { useEffect, useRef, useState } from "react";
import PriyaAvatar from "./PriyaAvatar";
import { chatWithPriya, demoChatWithPriya } from "../services/api";
import "./DemoChat.css";
import { playPriyaReplySound, primePriyaAudioContext } from "../utils/priyaReplySound";

const WELCOME = "Hi, I'm Priya, your AI interview coach. What would you like to feel more confident about?";
const SUGGESTIONS = [
  "Help me introduce myself",
  "How do I prepare for a technical interview?",
  "Give me tips to reduce interview nervousness",
];

export default function DemoChat({ onClose, candidateId = null }) {
  const [messages, setMessages] = useState([{ role: "assistant", text: WELCOME }]);
  const [draft, setDraft] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const endRef = useRef(null);
  const inputRef = useRef(null);
  const audioContextRef = useRef(null);

  useEffect(() => {
    inputRef.current?.focus();
  }, []);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [messages, loading]);

  const sendMessage = async (value = draft) => {
    const message = value.trim();
    if (!message || loading) return;
    const history = messages.slice(-8).map(({ role, text }) => ({ role, content: text }));
    setMessages((current) => [...current, { role: "user", text: message }]);
    setDraft("");
    setError("");
    const audioContext = primePriyaAudioContext(audioContextRef);
    const startedAt = Date.now();
    setLoading(true);
    try {
      const response = candidateId
        ? await chatWithPriya(candidateId, message, history)
        : await demoChatWithPriya(message, history);
      const remainingTypingTime = 1400 - (Date.now() - startedAt);
      if (remainingTypingTime > 0) await new Promise((resolve) => window.setTimeout(resolve, remainingTypingTime));
      setMessages((current) => [...current, { role: "assistant", text: response.message }]);
      playPriyaReplySound(audioContext);
    } catch (requestError) {
      setError(requestError.message || "Priya couldn't reply just now. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="priya-demo-overlay" role="dialog" aria-modal="true" aria-labelledby="priya-demo-title">
      <section className="priya-demo-window">
        <header className="priya-demo-header">
          <div className="priya-demo-identity">
            <PriyaAvatar className="priya-demo-avatar" />
            <div>
              <h2 id="priya-demo-title">Meet Priya</h2>
              <p><span className="priya-demo-online-dot" /> AI interview coach · {candidateId ? "Your private chat" : "Guest demo"}</p>
            </div>
          </div>
          <button className="priya-demo-close" type="button" onClick={onClose} aria-label="Close Priya chat">×</button>
        </header>

        <div className="priya-demo-intro">
          <span>YOUR PRACTICE PARTNER</span>
          <p>Ask questions, practise responses, and build interview confidence. {candidateId ? "Your account gives you access to the full practice platform." : "No account needed for this chat."}</p>
        </div>

        <div className="priya-demo-history" role="log" aria-live="polite" aria-relevant="additions">
          {messages.map((item, index) => (
            <div className={`priya-demo-message ${item.role}`} key={`${item.role}-${index}`}>
              {item.role === "assistant" && <PriyaAvatar className="priya-demo-message-avatar" />}
              <div className="priya-demo-bubble">
                <span>{item.role === "assistant" ? "Priya" : "You"}</span>
                <p>{item.text}</p>
              </div>
            </div>
          ))}
          {loading && (
            <div className="priya-demo-message assistant">
              <PriyaAvatar className="priya-demo-message-avatar" />
              <div className="priya-demo-bubble"><span>Priya</span><p className="priya-demo-typing">Priya is thinking <i /><i /><i /></p></div>
            </div>
          )}
          <div ref={endRef} />
        </div>

        {messages.length === 1 && (
          <div className="priya-demo-suggestions" aria-label="Suggested questions">
            {SUGGESTIONS.map((suggestion) => (
              <button type="button" key={suggestion} disabled={loading} onClick={() => sendMessage(suggestion)}>{suggestion}</button>
            ))}
          </div>
        )}
        {error && <p className="priya-demo-error" role="alert">{error}</p>}
        <form className="priya-demo-composer" onSubmit={(event) => { event.preventDefault(); sendMessage(); }}>
          <label className="sr-only" htmlFor="priya-demo-input">Message Priya</label>
          <textarea
            id="priya-demo-input"
            ref={inputRef}
            rows={1}
            maxLength={2000}
            placeholder="Ask Priya anything about interviews..."
            value={draft}
            onChange={(event) => setDraft(event.target.value)}
            onKeyDown={(event) => { if (event.key === "Enter" && !event.shiftKey) { event.preventDefault(); sendMessage(); } }}
            disabled={loading}
          />
          <button type="submit" disabled={!draft.trim() || loading} aria-label="Send message to Priya">
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="m21 3-7.2 18-3.9-7.9L2 9.2 21 3Z" /><path d="M9.9 13.1 21 3" /></svg>
          </button>
        </form>
        <p className="priya-demo-disclaimer">Priya is an AI coach. {candidateId ? "Your chat is processed for replies and is not saved to your account." : "Guest demo messages are processed to generate replies and are not saved to an account."}</p>
      </section>
    </div>
  );
}
