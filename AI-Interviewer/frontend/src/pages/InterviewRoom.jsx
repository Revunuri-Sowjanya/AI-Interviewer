import { useEffect, useRef, useState } from "react";
import ChatMessage from "../components/ChatMessage";
import VideoPanel from "../components/VideoPanel";
import { playPriyaReplySound, primePriyaAudioContext } from "../utils/priyaReplySound";

export default function InterviewRoom({ interview, messages, onSubmit, onEnd, loading, mode, videoStatus, onTextFallback, onPause, onResume, evaluationFailed, evaluationNotice, onRetryEvaluation }) {
  const videoMode = mode === "video";
  const question = interview?.current_question;
  const [remainingSeconds, setRemainingSeconds] = useState(interview?.remaining_seconds ?? 0);
  const deadline = useRef(Date.now() + (interview?.remaining_seconds ?? 0) * 1000);
  const expirationHandled = useRef(false);
  const chatHistoryRef = useRef(null);
  const audioContextRef = useRef(null);
  const allQuestionsAnswered = Boolean(
    interview
    && !question
    && interview.answered_count >= interview.question_count
  );
  const [answer, setAnswer] = useState("");
  const [assistantTyping, setAssistantTyping] = useState(false);

  useEffect(() => {
    const remaining = Math.max(0, interview?.remaining_seconds ?? 0);
    deadline.current = Date.now() + remaining * 1000;
    setRemainingSeconds(remaining);
  }, [interview?.remaining_seconds, interview?.status]);

  useEffect(() => {
    if (interview?.status !== "in_progress") return undefined;
    const timer = window.setInterval(() => {
      setRemainingSeconds(Math.max(0, Math.ceil((deadline.current - Date.now()) / 1000)));
    }, 1000);
    return () => window.clearInterval(timer);
  }, [interview?.status]);

  useEffect(() => {
    if (remainingSeconds !== 0 || interview?.status !== "in_progress" || loading || expirationHandled.current) return;
    expirationHandled.current = true;
    onEnd();
  }, [remainingSeconds, interview?.status, loading, onEnd]);

  useEffect(() => {
    chatHistoryRef.current?.scrollTo({
      top: chatHistoryRef.current.scrollHeight,
      behavior: "smooth",
    });
  }, [assistantTyping, messages]);

  const submit = async () => {
    if (!answer.trim()) return;
    const submittedAnswer = answer;
    setAnswer("");
    setAssistantTyping(true);
    const audioContext = primePriyaAudioContext(audioContextRef);
    try {
      const succeeded = await onSubmit(submittedAnswer);
      if (succeeded) playPriyaReplySound(audioContext);
    } finally {
      setAssistantTyping(false);
    }
  };

  const formattedTime = `${Math.floor(remainingSeconds / 60)}:${String(remainingSeconds % 60).padStart(2, "0")}`;
  const timerLabel = interview?.status === "paused" ? `Paused · ${formattedTime} remaining` : `${formattedTime} remaining`;

  return (
    <main className={`interview-room ${videoMode ? "with-video" : ""}`}>
      {videoMode && (
        <aside>
          <VideoPanel status={videoStatus} />
          <p className="fallback-note">Speak naturally with the avatar. It will ask your planned questions and relevant follow-ups. Your transcript is evaluated when you end the interview.</p>
        </aside>
      )}
      <section className="chat-shell">
        <header>
          <div>
            {videoMode ? (
              <>
                <p className="eyebrow">Live video interview · {timerLabel}</p>
                <h2>Speak with your Beyond Presence interviewer</h2>
              </>
            ) : (
              <>
                <p className="eyebrow">{allQuestionsAnswered ? "All questions answered" : `Question ${question?.sequence_number || (interview?.answered_count || 0) + 1}`} · {timerLabel}</p>
                <h2>{question?.question || (allQuestionsAnswered ? "End the interview to review your report." : "Preparing interview…")}</h2>
              </>
            )}
          </div>
          <div className="room-actions">
            {videoMode && <button className="text-button" disabled={loading} onClick={onTextFallback}>{loading ? "Saving transcript…" : "Continue in text"}</button>}
            {!videoMode && (interview?.status === "paused"
              ? <button className="text-button" onClick={onResume}>Resume</button>
              : onPause && <button className="text-button" onClick={onPause}>Pause</button>)}
            <button className="text-button" disabled={loading} onClick={onEnd}>{loading ? "Finishing…" : "End interview"}</button>
          </div>
        </header>
        {!videoMode && (
          <>
            <div className="chat-history" ref={chatHistoryRef} role="log" aria-live="polite" aria-relevant="additions">
              {messages.map((message, index) => <ChatMessage key={index} role={message.role}>{message.text}</ChatMessage>)}
              {assistantTyping && <ChatMessage role="assistant" typing />}
            </div>
            {evaluationNotice && <div className="notice" role="status">{evaluationNotice}</div>}
            {evaluationFailed && <div className="error evaluation-error">Your answer is saved, but evaluation failed. Retry evaluation before continuing. <button className="secondary" disabled={loading} onClick={onRetryEvaluation}>Retry evaluation</button></div>}
            <div className="composer">
              <textarea value={answer} onChange={(event) => setAnswer(event.target.value)} placeholder={allQuestionsAnswered ? "All planned questions are complete." : interview?.status === "paused" ? "Resume to continue answering…" : "Type your answer…"} disabled={loading || !question || interview?.status === "paused" || evaluationFailed} />
              <button className="secondary" disabled={!answer || loading} onClick={() => setAnswer("")}>Clear</button>
              <button className="primary" disabled={loading || !answer.trim() || !question || interview?.status === "paused" || evaluationFailed} onClick={submit}>{loading ? "Evaluating…" : "Submit answer"}</button>
            </div>
          </>
        )}
      </section>
    </main>
  );
}
