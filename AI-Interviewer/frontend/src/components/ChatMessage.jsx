import PriyaAvatar from "./PriyaAvatar";

export default function ChatMessage({ role, children, typing = false }) {
  const isAssistant = role === "assistant";
  return (
    <div className={`chat-message ${role}`}>
      {isAssistant && <PriyaAvatar className="chat-message-avatar" />}
      <div className="chat-message-content">
        <b>{isAssistant ? "Priya" : "You"}</b>
        {typing
          ? (
            <p className="chat-typing" role="status">
              Priya is typing
              <i /><i /><i />
            </p>
          )
          : <p>{children}</p>}
      </div>
    </div>
  );
}
