export default function VideoPanel({ status }) {
  if (status?.mode === "managed_agent" && status.url) {
    return (
      <div className="video-panel">
        <iframe
          src={status.url}
          title="Beyond Presence practice interviewer"
          allow="camera; microphone; autoplay; fullscreen"
          allowFullScreen
          referrerPolicy="no-referrer"
        />
      </div>
    );
  }
  return (
    <div className="video-panel">
      <p className="fallback-note">{status?.message || "Beyond Presence interviewer is not connected."}</p>
    </div>
  );
}
