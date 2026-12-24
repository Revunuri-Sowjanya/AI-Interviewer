export default function InterviewSetup({ timeLimit, setTimeLimit, mode, setMode, videoStatus, loading, onStart }) {
  return (
    <main className="page narrow">
      <p className="eyebrow">Interview setup</p>
      <h2>Choose your practice format</h2>
      <fieldset>
        <legend>Time limit</legend>
        <div className="choice-row">
          {[10, 15, 20, 30].map((value) => <button key={value} className={timeLimit === value ? "choice active" : "choice"} onClick={() => setTimeLimit(value)}><strong>{value}</strong><span>minutes</span></button>)}
        </div>
      </fieldset>
      <fieldset>
        <legend>Interview mode</legend>
        <div className="choice-row">
          <button className={mode === "text" ? "choice active" : "choice"} onClick={() => setMode("text")}><strong>Text</strong><span>Chat-style answers</span></button>
          <button className={mode === "video" ? "choice active" : "choice"} onClick={() => setMode("video")}><strong>Video</strong><span>{videoStatus?.mode === "checking" ? "Checking avatar…" : videoStatus?.available ? "Beyond Presence avatar" : "Unavailable"}</span></button>
        </div>
      </fieldset>
      {mode === "video" && <div className={videoStatus?.available ? "notice" : "error"} role="status">
        {videoStatus?.message || "Checking Beyond Presence avatar availability."}
        {videoStatus?.available && " Beyond Presence handles the live conversation; allow microphone and camera access in the embedded interviewer."}
      </div>}
      <p className="notice">The interviewer will keep asking relevant questions until the time limit. You can end the interview early.</p>
      <button className="primary" disabled={loading || videoStatus?.mode === "checking" || (mode === "video" && !videoStatus?.available)} onClick={onStart}>{loading ? "Starting interview…" : "Start interview"}</button>
    </main>
  );
}
