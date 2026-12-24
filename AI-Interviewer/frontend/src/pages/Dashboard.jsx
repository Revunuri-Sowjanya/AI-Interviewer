import { useEffect, useMemo, useRef, useState } from "react";
import PriyaAvatar from "../components/PriyaAvatar";
import BrandMark from "../components/BrandMark";
import { playPriyaReplySound, primePriyaAudioContext } from "../utils/priyaReplySound";
import * as api from "../services/api";
import "./Account.css";

function DashboardIcon({ name }) {
  const paths = {
    arrow: (
      <>
        <path d="M4.75 12h14.5" />
        <path d="m13 5.75 6.25 6.25L13 18.25" />
      </>
    ),
    chevron: <path d="m8 10 4 4 4-4" />,
    refresh: (
      <>
        <path d="M20 7v5h-5" />
        <path d="M19 12a7.5 7.5 0 0 0-13.3-4.8L4 9" />
        <path d="M4 17v-5h5" />
        <path d="M5 12a7.5 7.5 0 0 0 13.3 4.8L20 15" />
      </>
    ),
    spark: (
      <>
        <path d="m12 3 1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8L12 3Z" />
        <path d="m19 14 .9 2.1L22 17l-2.1.9L19 20l-.9-2.1L16 17l2.1-.9L19 14Z" />
      </>
    ),
    text: (
      <>
        <path d="M5 5.5h14a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2h-8l-5 3v-3h-1a2 2 0 0 1-2-2v-9a2 2 0 0 1 2-2Z" />
        <path d="M8 10h8M8 14h5" />
      </>
    ),
    video: (
      <>
        <rect x="3" y="6" width="12" height="12" rx="2" />
        <path d="m15 10 6-3v10l-6-3" />
      </>
    ),
    send: (
      <>
        <path d="m21 3-7.2 18-3.9-7.9L2 9.2 21 3Z" />
        <path d="M9.9 13.1 21 3" />
      </>
    ),
  };
  return (
    <svg aria-hidden="true" viewBox="0 0 24 24" focusable="false">
      {paths[name]}
    </svg>
  );
}

function formatDate(value) {
  if (!value) return "Date unavailable";
  const date = new Date(value);
  return Number.isNaN(date.getTime())
    ? "Date unavailable"
    : new Intl.DateTimeFormat(undefined, { dateStyle: "medium" }).format(date);
}

function statusLabel(status) {
  if (status === "in_progress") return "In progress";
  if (status === "paused") return "Paused";
  if (status === "completed") return "Completed";
  if (status === "incomplete") return "Partial report";
  return "Not completed";
}

export default function Dashboard({
  account,
  refreshToken,
  actionError,
  actionLoading,
  onStartInterview,
  onContinueInterview,
  onReviewReport,
  onShowHome,
  onNavigatePage,
  onLogout,
  onDeleteAccount,
  onOpenPriya,
}) {
  const [interviews, setInterviews] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [refreshKey, setRefreshKey] = useState(0);
  const [chatMessages, setChatMessages] = useState([
    {
      role: "assistant",
      text: "Hi, I'm Priya, your AI interview coach. What would you like to feel more confident about?",
    },
  ]);
  const [chatDraft, setChatDraft] = useState("");
  const [chatLoading, setChatLoading] = useState(false);
  const [chatError, setChatError] = useState("");
  const chatEndRef = useRef(null);
  const audioContextRef = useRef(null);

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError("");
    api.getCandidateInterviews(account.id)
      .then((items) => {
        if (active) {
          setInterviews(items);
          setError("");
        }
      })
      .catch((requestError) => {
        if (active) setError(requestError.message);
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => { active = false; };
  }, [account.id, refreshKey, refreshToken]);

  const scores = useMemo(
    () => interviews.map((item) => item.overall_score).filter((score) => score !== null && score !== undefined),
    [interviews],
  );
  const averageScore = scores.length
    ? Math.round(scores.reduce((total, score) => total + score, 0) / scores.length)
    : null;

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [chatLoading, chatMessages]);

  const sendChatMessage = async (event) => {
    event.preventDefault();
    const message = chatDraft.trim();
    if (!message || chatLoading) return;

    const history = chatMessages.slice(-8).map(({ role, text }) => ({
      role,
      content: text,
    }));
    const audioContext = primePriyaAudioContext(audioContextRef);
    const startedAt = Date.now();
    setChatMessages((current) => [...current, { role: "user", text: message }]);
    setChatDraft("");
    setChatError("");
    setChatLoading(true);

    try {
      const response = await api.chatWithPriya(account.id, message, history);
      const remainingTypingTime = 1400 - (Date.now() - startedAt);
      if (remainingTypingTime > 0) {
        await new Promise((resolve) => window.setTimeout(resolve, remainingTypingTime));
      }
      setChatMessages((current) => [...current, { role: "assistant", text: response.message }]);
      playPriyaReplySound(audioContext);
    } catch (requestError) {
      setChatError(requestError.message);
    } finally {
      setChatLoading(false);
    }
  };

  const deleteAccount = () => {
    if (window.confirm("Delete your account, interview history, resumes, and all associated data? This cannot be undone.")) {
      onDeleteAccount();
    }
  };

  const navigatePage = (event, page) => {
    event.preventDefault();
    onNavigatePage(page);
  };

  return (
    <main className="dashboard-page">
      <header className="dashboard-header">
        <button className="account-brand" type="button" onClick={onShowHome}>
          <span className="account-brand-mark"><BrandMark /></span>
          <span>AI Interviewer</span>
        </button>
        <nav className="dashboard-nav" aria-label="Account navigation">
          <button disabled={actionLoading} type="button" onClick={onShowHome}>Home</button>
          <a href="/how-it-works" onClick={(event) => navigatePage(event, "how")}>How it works</a>
          <a href="/features" onClick={(event) => navigatePage(event, "features")}>Features</a>
          <a href="/why-ai-interviewer" onClick={(event) => navigatePage(event, "why")}>Why AI Interviewer</a>
          <a href="/faq" onClick={(event) => navigatePage(event, "faq")}>FAQ</a>
          <details className="dashboard-profile-menu">
            <summary aria-label="Open account options">
              <span className="dashboard-avatar" aria-hidden="true">{account.display_name.trim().charAt(0).toUpperCase()}</span>
              <span className="dashboard-profile-label">{account.display_name.split(" ")[0]}</span>
              <DashboardIcon name="chevron" />
            </summary>
            <div>
              <strong>{account.display_name}</strong>
              <span>{account.email}</span>
              <button
                className="dashboard-delete-menu"
                disabled={actionLoading}
                type="button"
                onClick={deleteAccount}
              >
                Delete account
              </button>
            </div>
          </details>
          <button className="dashboard-signout" disabled={actionLoading} type="button" onClick={onLogout}>Sign out</button>
        </nav>
      </header>

      <section className="dashboard-main">
        <div className="dashboard-welcome">
          <div>
            <span className="account-eyebrow">YOUR PRACTICE DASHBOARD</span>
            <h1>Welcome back, {account.display_name.split(" ")[0]}.</h1>
            <p>Your interview practice and feedback, all in one place.</p>
          </div>
          <button className="dashboard-primary" disabled={actionLoading} type="button" onClick={onStartInterview}>
            Start a new interview <DashboardIcon name="arrow" />
          </button>
        </div>

        {actionError && <div className="account-error dashboard-action-error" role="alert">{actionError}</div>}

        <div className="dashboard-stat-grid" aria-label="Interview summary">
          <article><span>Total sessions</span><strong>{interviews.length}</strong><small>Practice interviews saved</small></article>
          <article><span>Completed reports</span><strong>{scores.length}</strong><small>Sessions with evaluated scores</small></article>
          <article><span>Average score</span><strong>{averageScore === null ? "—" : `${averageScore}/100`}</strong><small>Across your scored sessions</small></article>
        </div>

        <section className="dashboard-priya-launch" aria-label="Priya AI interview coach">
          <div className="dashboard-coach-identity">
            <PriyaAvatar className="dashboard-coach-avatar" />
            <div>
              <h2>Need interview guidance?</h2>
              <p>Continue your conversation with Priya, your AI interview coach.</p>
            </div>
          </div>
          <button className="dashboard-primary" type="button" onClick={onOpenPriya}>
            Chat with Priya <DashboardIcon name="arrow" />
          </button>
        </section>

        <section className="dashboard-history" aria-labelledby="history-title">
          <div className="dashboard-section-heading">
            <div>
              <h2 id="history-title">Your interviews</h2>
              <p>Continue an active session or revisit a completed report.</p>
            </div>
            <button className="dashboard-refresh" disabled={actionLoading} type="button" onClick={() => setRefreshKey((key) => key + 1)}>
              <DashboardIcon name="refresh" /> Refresh
            </button>
          </div>

          {error && <div className="account-error" role="alert">{error}</div>}
          {loading && <p className="dashboard-empty">Loading your interview history…</p>}
          {!loading && !error && interviews.length === 0 && (
            <div className="dashboard-empty-state">
              <span className="dashboard-empty-icon" aria-hidden="true"><DashboardIcon name="spark" /></span>
              <h3>Your practice journey starts here</h3>
              <p>Start an interview to get role-focused questions and feedback saved to your account.</p>
              <button className="dashboard-primary" disabled={actionLoading} type="button" onClick={onStartInterview}>Start your first interview <DashboardIcon name="arrow" /></button>
            </div>
          )}
          {!loading && interviews.length > 0 && (
            <div className="dashboard-interview-list">
              {interviews.map((interview) => {
                const hasReport = interview.status === "completed" || interview.status === "incomplete";
                const canContinue = interview.status === "in_progress" || interview.status === "paused";
                return (
                  <article className="dashboard-interview" key={interview.id}>
                    <div className="dashboard-interview-icon" aria-hidden="true">
                      <DashboardIcon name={interview.mode === "video" ? "video" : "text"} />
                    </div>
                    <div className="dashboard-interview-details">
                      <h3>{interview.target_role}</h3>
                      <p>{formatDate(interview.started_at)} · {interview.mode === "video" ? "Video" : "Text"} · {interview.time_limit_minutes} min</p>
                    </div>
                    <span className={`dashboard-status dashboard-status-${interview.status}`}>{statusLabel(interview.status)}</span>
                    <div className="dashboard-interview-score">
                      {interview.overall_score === null || interview.overall_score === undefined
                        ? "—"
                        : `${interview.overall_score}/100`}
                    </div>
                    <button
                      className="dashboard-row-action"
                      disabled={actionLoading}
                      type="button"
                      onClick={() => {
                        if (hasReport) onReviewReport(interview);
                        else if (canContinue) onContinueInterview(interview);
                        else onStartInterview();
                      }}
                    >
                      {hasReport ? "View report" : canContinue ? "Continue" : "Start new"} <DashboardIcon name="arrow" />
                    </button>
                  </article>
                );
              })}
            </div>
          )}
        </section>

        <footer className="dashboard-footer">
          <span>Practice estimates are coaching feedback, not hiring decisions.</span>
        </footer>
      </section>
    </main>
  );
}
