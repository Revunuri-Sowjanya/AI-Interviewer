import { useCallback, useEffect, useState } from "react";
import Landing from "./pages/Landing";
import MarketingLanding from "./pages/MarketingLanding";
import AccountAccess from "./pages/AccountAccess";
import Dashboard from "./pages/Dashboard";
import Details from "./pages/Details";
import ResumeUpload from "./pages/ResumeUpload";
import ResumeReview from "./pages/ResumeReview";
import InterviewSetup from "./pages/InterviewSetup";
import InterviewRoom from "./pages/InterviewRoom";
import Results from "./pages/Results";
import Progress from "./components/Progress";
import DemoChat from "./components/DemoChat";
import BrandMark from "./components/BrandMark";
import * as api from "./services/api";

const EMPTY_PROFILE = { skills: [], education: [], projects: [], experience: [], internships: [], certifications: [] };

const MARKETING_PATHS = {
  home: "/home",
  how: "/how-it-works",
  features: "/features",
  why: "/why-ai-interviewer",
  faq: "/faq",
};

function routeFromPath(pathname) {
  const marketingPage = Object.entries(MARKETING_PATHS).find(([, path]) => path === pathname)?.[0];
  if (marketingPage) return { screen: "marketing", marketingPage, step: 0 };
  if (pathname === "/") return { screen: "login", marketingPage: "home", step: 0 };
  if (pathname === "/login") return { screen: "login", marketingPage: "home", step: 0 };
  if (pathname === "/register") return { screen: "register", marketingPage: "home", step: 0 };
  if (pathname === "/dashboard") return { screen: "dashboard", marketingPage: "home", step: 0 };
  if (pathname === "/interview") return { screen: "interview", marketingPage: "home", step: 1 };
  if (pathname === "/report") return { screen: "interview", marketingPage: "home", step: 6 };
  if (pathname === "/auth/callback") return { screen: "google-callback", marketingPage: "home", step: 0 };
  return { screen: "login", marketingPage: "home", step: 0 };
}

function pathForScreen(screen, marketingPage, step) {
  if (screen === "marketing") return MARKETING_PATHS[marketingPage] || MARKETING_PATHS.home;
  if (screen === "login") return "/login";
  if (screen === "register") return "/register";
  if (screen === "dashboard") return "/dashboard";
  if (screen === "interview") return step === 6 ? "/report" : "/interview";
  if (screen === "google-callback") return "/auth/callback";
  return "/";
}

const GOOGLE_AUTH_ERRORS = {
  google_access_denied: "Google sign-in was cancelled.",
  google_account_failed: "Your Google account could not be created. Please try again.",
  google_auth_failed: "Google sign-in could not be completed. Please try again.",
  google_email_unverified: "Google sign-in requires a verified email address.",
  google_not_configured: "Google sign-in is not configured on the server yet.",
  google_profile_incomplete: "Google did not provide a complete verified profile.",
  oauth_state_invalid: "Google sign-in could not be verified. Please try again.",
};

export default function App() {
  const [initialRoute] = useState(() => routeFromPath(window.location.pathname));
  const [screen, setScreen] = useState(initialRoute.screen);
  const [account, setAccount] = useState(null);
  const [dashboardRefresh, setDashboardRefresh] = useState(0);
  const [demoChatOpen, setDemoChatOpen] = useState(false);
  const [step, setStep] = useState(initialRoute.step);
  const [marketingPage, setMarketingPage] = useState(initialRoute.marketingPage);
  const [authReady, setAuthReady] = useState(false);
  const [name, setName] = useState("");
  const [role, setRole] = useState("");
  const [level, setLevel] = useState("entry_level");
  const [consent, setConsent] = useState(false);
  const [candidateId, setCandidateId] = useState("");
  const [file, setFile] = useState(null);
  const [resumeId, setResumeId] = useState(null);
  const [profile, setProfile] = useState(EMPTY_PROFILE);
  const [timeLimit, setTimeLimit] = useState(15);
  const [mode, setMode] = useState("video");
  const [videoStatus, setVideoStatus] = useState({
    configured: false,
    available: false,
    mode: "checking",
    message: "Checking Beyond Presence avatar availability.",
  });
  const [interviewId, setInterviewId] = useState("");
  const [interview, setInterview] = useState(null);
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [report, setReport] = useState(null);
  const [evaluationFailed, setEvaluationFailed] = useState(false);
  const [evaluationNotice, setEvaluationNotice] = useState("");

  useEffect(() => {
    let active = true;
    const savedCandidateId = window.localStorage.getItem("ai-interviewer-candidate") || "";
    const savedSessionToken = window.localStorage.getItem("ai-interviewer-token") || "";
    setCandidateId(savedCandidateId);
    api.getVideoStatus()
      .then((status) => {
        if (active) setVideoStatus(status);
      })
      .catch((err) => {
        if (active) {
          setVideoStatus({
            configured: false,
            available: false,
            mode: "unavailable",
            message: `Could not check Beyond Presence availability: ${err.message}`,
          });
        }
      });
    const restoreSession = async () => {
      if (!active) return;
      if (initialRoute.screen === "google-callback") {
        const callbackUrl = new URL(window.location.href);
        const callbackParams = new URLSearchParams(callbackUrl.hash.slice(1));
        const callbackError = callbackParams.get("error");
        const callbackCode = callbackParams.get("code");
        window.history.replaceState({}, "", "/");
        if (callbackError) {
          setError(GOOGLE_AUTH_ERRORS[callbackError] || "Google sign-in could not be completed. Please try again.");
          setScreen("login");
        } else if (callbackCode) {
          try {
            const signedInAccount = await api.exchangeGoogleSignInCode(callbackCode);
            if (!active) return;
            setAccount({
              id: signedInAccount.id,
              display_name: signedInAccount.display_name,
              email: signedInAccount.email,
            });
            window.sessionStorage.removeItem("ai-interviewer-demo-mode");
            setCandidateId(signedInAccount.id);
            setName(signedInAccount.display_name);
            window.localStorage.setItem("ai-interviewer-candidate", signedInAccount.id);
            window.localStorage.setItem("ai-interviewer-token", signedInAccount.session_token);
            await continueAfterAuthentication();
          } catch (err) {
            setError(err.message);
            setScreen("login");
          }
        } else {
          setError("Google sign-in could not be completed. Please try again.");
          setScreen("login");
        }
        setAuthReady(true);
        return;
      }

      let restoredAccount = null;
      if (savedCandidateId && savedSessionToken) {
        try {
          const savedProfile = await api.getAccount(savedCandidateId);
          if (!active) return;
          setCandidateId(savedProfile.id);
          setName(savedProfile.display_name);
          if (savedProfile.email) {
            restoredAccount = savedProfile;
            setAccount(savedProfile);
            window.sessionStorage.removeItem("ai-interviewer-demo-mode");
          } else {
            setAccount(null);
          }
        } catch (requestError) {
          if (!active) return;
          if (requestError.status === 401 || requestError.status === 404) {
            window.localStorage.removeItem("ai-interviewer-candidate");
            window.localStorage.removeItem("ai-interviewer-token");
            setCandidateId("");
            setAccount(null);
          } else {
            setError(`Could not verify your saved sign-in: ${requestError.message}`);
          }
        }
      } else if (savedCandidateId || savedSessionToken) {
        window.localStorage.removeItem("ai-interviewer-candidate");
        window.localStorage.removeItem("ai-interviewer-token");
        setCandidateId("");
      }

      if (!active) return;
      setScreen(!restoredAccount && !["login", "register"].includes(initialRoute.screen)
        ? "login"
        : initialRoute.screen);
      setAuthReady(true);
    };
    restoreSession();
    return () => { active = false; };
  }, [initialRoute]);

  useEffect(() => {
    const syncRoute = () => {
      const route = routeFromPath(window.location.pathname);
      if (!account && !["login", "register", "google-callback"].includes(route.screen)) {
        setScreen("login");
        window.history.replaceState({}, "", "/login");
        return;
      }
      setScreen(route.screen);
      setMarketingPage(route.marketingPage);
      if (route.screen === "interview") setStep(route.step);
    };
    window.addEventListener("popstate", syncRoute);
    return () => window.removeEventListener("popstate", syncRoute);
  }, [account]);

  useEffect(() => {
    if (!authReady) return;
    if (!account && (screen === "dashboard" || screen === "interview")) {
      setScreen("login");
    }
  }, [account, authReady, screen]);

  useEffect(() => {
    if (!authReady) return;
    const nextPath = pathForScreen(screen, marketingPage, step);
    if (window.location.pathname !== nextPath) {
      window.history.pushState({}, "", nextPath);
      window.scrollTo(0, 0);
    }
  }, [authReady, marketingPage, screen, step]);

  const createCandidate = async () => {
    setLoading(true);
    setError("");
    try {
      const candidate = await api.createCandidate(name.trim());
      setCandidateId(candidate.id);
      window.localStorage.setItem("ai-interviewer-candidate", candidate.id);
      window.localStorage.setItem("ai-interviewer-token", candidate.session_token);
      setStep(2);
    } catch (err) { setError(err.message); }
    finally { setLoading(false); }
  };

  const submitAccountAccess = async (payload, action) => {
    setLoading(true);
    setError("");
    try {
      const registrationPayload = action === "register"
        && !account
        && window.localStorage.getItem("ai-interviewer-candidate")
        && window.localStorage.getItem("ai-interviewer-token")
        ? {
            ...payload,
            legacy_candidate_id: window.localStorage.getItem("ai-interviewer-candidate"),
          }
        : payload;
      const signedInAccount = action === "register"
        ? await api.register(registrationPayload)
        : await api.login(payload);
      setAccount({
        id: signedInAccount.id,
        display_name: signedInAccount.display_name,
        email: signedInAccount.email,
      });
      window.sessionStorage.removeItem("ai-interviewer-demo-mode");
      setCandidateId(signedInAccount.id);
      setName(signedInAccount.display_name);
      window.localStorage.setItem("ai-interviewer-candidate", signedInAccount.id);
      window.localStorage.setItem("ai-interviewer-token", signedInAccount.session_token);
      window.localStorage.removeItem("ai-interviewer-interview");
      window.localStorage.removeItem("ai-interviewer-video");
      setInterviewId("");
      setInterview(null);
      setReport(null);
      setMessages([]);
      await continueAfterAuthentication();
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading(false);
    }
  };

  const continueDetails = () => {
    if (candidateId) {
      setStep(2);
      return;
    }
    createCandidate();
  };

  const startNewInterview = async () => {
    setError("");
    if (!account) {
      window.sessionStorage.setItem("ai-interviewer-start-interview", "true");
      setScreen("login");
      return;
    }
    if (interview?.mode === "video" && interview.status === "in_progress" && interviewId) {
      setLoading(true);
      try {
        const saved = await api.finishVideoSegment(interviewId);
        setInterview(saved);
        setMode("text");
        await closeVideoSession();
        setDashboardRefresh((current) => current + 1);
      } catch (requestError) {
        setError(`Could not safely finish the previous video session: ${requestError.message}`);
        setLoading(false);
        return;
      }
      setLoading(false);
    }
    window.localStorage.removeItem("ai-interviewer-interview");
    window.localStorage.removeItem("ai-interviewer-video");
    setRole("");
    setLevel("entry_level");
    setFile(null);
    setResumeId(null);
    setProfile(EMPTY_PROFILE);
    setConsent(false);
    setMode("video");
    setStep(1);
    setScreen("interview");
  };

  const continueAfterAuthentication = async () => {
    const shouldStartInterview = window.sessionStorage.getItem("ai-interviewer-start-interview") === "true";
    window.sessionStorage.removeItem("ai-interviewer-start-interview");
    window.sessionStorage.removeItem("ai-interviewer-demo-mode");
    if (shouldStartInterview) {
      await startNewInterview();
    } else {
      setScreen("dashboard");
    }
  };

  const startInterviewFromMarketing = () => {
    setError("");
    window.sessionStorage.removeItem("ai-interviewer-demo-mode");
    if (account) {
      startNewInterview();
      return;
    }
    window.sessionStorage.setItem("ai-interviewer-start-interview", "true");
    setScreen("login");
  };

  const startDemo = () => {
    setError("");
    // Guests stay on the login screen; only the Priya demo overlay is unlocked.
    if (!account) setScreen("login");
    setDemoChatOpen(true);
  };

  const uploadResume = async () => {
    setLoading(true);
    setError("");
    try {
      const resume = await api.uploadResume(candidateId, file);
      setResumeId(resume.id);
      setProfile(resume.profile);
      setStep(3);
    } catch (err) { setError(err.message); }
    finally { setLoading(false); }
  };

  const continueWithoutResume = () => {
    setResumeId(null);
    setProfile(EMPTY_PROFILE);
    setStep(4);
  };

  const continueReview = async () => {
    setLoading(true);
    try {
      if (resumeId) await api.updateResume(resumeId, profile);
      setStep(4);
    } catch (err) { setError(err.message); }
    finally { setLoading(false); }
  };

  const startInterview = async () => {
    if (!account) {
      setScreen("login");
      return;
    }
    setLoading(true);
    setError("");
    let videoSession = null;
    let createdInterview = null;
    try {
      const selectedMode = mode;
      if (selectedMode === "video") {
        if (!videoStatus?.available) {
          throw new Error(videoStatus?.message || "Beyond Presence video is unavailable.");
        }
      }
      createdInterview = await api.createInterview({ candidate_id: candidateId, resume_id: resumeId, target_role: role, experience_level: level, mode: selectedMode, question_count: 5, time_limit_minutes: timeLimit });
      if (selectedMode === "video") {
        videoSession = await api.createVideoSession(candidateId, createdInterview.id);
        if (videoSession.mode !== "managed_agent" || !videoSession.url) {
          throw new Error(videoSession.message || "Beyond Presence did not provide a managed interviewer.");
        }
      }
      if (videoSession) {
        setVideoStatus(videoSession);
        window.localStorage.setItem("ai-interviewer-video", JSON.stringify(videoSession));
      }
      setInterviewId(createdInterview.id);
      window.localStorage.setItem("ai-interviewer-interview", createdInterview.id);
      setInterview(createdInterview);
      setMode(selectedMode);
      setMessages(createdInterview.current_question ? [{ role: "assistant", text: createdInterview.current_question.question }] : []);
      setEvaluationFailed(false);
      setEvaluationNotice("");
      setStep(5);
    } catch (err) {
      let message = err.message;
      if (videoSession?.id) {
        try {
          await api.endVideoSession(videoSession.id);
        } catch (closeError) {
          message += ` The unused avatar session could not be closed: ${closeError.message}`;
        }
      }
      if (createdInterview?.id) {
        try {
          await api.deleteInterview(createdInterview.id);
        } catch (cleanupError) {
          message += ` The unused interview could not be removed: ${cleanupError.message}`;
        }
      }
      setError(message);
    }
    finally { setLoading(false); }
  };

  const submitAnswer = async (answer) => {
    const startedAt = Date.now();
    setLoading(true);
    setError("");
    try {
      const result = await api.submitAnswer(interviewId, answer);
      const remainingTypingTime = 1400 - (Date.now() - startedAt);
      if (remainingTypingTime > 0) {
        await new Promise((resolve) => window.setTimeout(resolve, remainingTypingTime));
      }
      setEvaluationFailed(result.evaluation_status === "error");
      setEvaluationNotice(result.evaluation?.evaluation_source === "local_fallback"
        ? "Groq evaluation is unavailable. This answer received a basic local estimate, not detailed AI feedback."
        : "");
      setMessages((old) => [...old, { role: "user", text: answer }]);
      if (result.follow_up) setMessages((old) => [...old, { role: "assistant", text: result.follow_up.question }]);
      else if (result.evaluation_status === "evaluated" && result.interview.current_question) setMessages((old) => [...old, { role: "assistant", text: result.interview.current_question.question }]);
      setInterview(result.interview);
      return true;
    } catch (err) { setError(err.message); }
    finally { setLoading(false); }
    return false;
  };

  const finishInterview = async () => {
    setLoading(true);
    try {
      const finalReport = await api.completeInterview(interviewId);
      if (mode === "video") {
        window.localStorage.removeItem("ai-interviewer-video");
        setVideoStatus((current) => ({ ...current, id: undefined, url: undefined, mode: "managed_agent" }));
      }
      setReport(finalReport);
      setStep(6);
      setDashboardRefresh((current) => current + 1);
    } catch (err) { setError(err.message); }
    finally { setLoading(false); }
  };

  const deleteInterviewData = async () => {
    setLoading(true);
    try {
      await closeVideoSession();
      await api.deleteInterview(interviewId);
      window.localStorage.removeItem("ai-interviewer-interview");
      window.localStorage.removeItem("ai-interviewer-video");
      setInterviewId("");
      setInterview(null);
      setReport(null);
      setMessages([]);
      setError("");
      setDashboardRefresh((current) => current + 1);
      setScreen("dashboard");
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading(false);
    }
  };

  const clearAccountSession = () => {
    window.sessionStorage.removeItem("ai-interviewer-start-interview");
    window.sessionStorage.removeItem("ai-interviewer-demo-mode");
    window.localStorage.removeItem("ai-interviewer-interview");
    window.localStorage.removeItem("ai-interviewer-candidate");
    window.localStorage.removeItem("ai-interviewer-token");
    window.localStorage.removeItem("ai-interviewer-video");
    setAccount(null);
    setCandidateId("");
    setInterviewId("");
    setInterview(null);
    setReport(null);
    setMessages([]);
    setStep(0);
  };

  const logout = async () => {
    setLoading(true);
    setError("");
    let logoutError = "";
    try {
      if (mode === "video" && interviewId && interview?.status === "in_progress") {
        await api.finishVideoSegment(interviewId);
      }
      await closeVideoSession();
      if (account) await api.logout(account.id);
    } catch (requestError) {
      logoutError = `Could not complete sign out cleanly: ${requestError.message}`;
    } finally {
      clearAccountSession();
      setError(logoutError);
      setMarketingPage("home");
      setScreen("login");
      setLoading(false);
    }
  };

  const deleteAccount = async () => {
    setLoading(true);
    setError("");
    try {
      await closeVideoSession();
      if (account) await api.deleteCandidate(account.id);
      clearAccountSession();
      setMarketingPage("home");
      setScreen("login");
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading(false);
    }
  };

  const openInterviewFromDashboard = async (item, showReport = false) => {
    setLoading(true);
    setError("");
    try {
      let saved = await api.getInterview(item.id);
      if (
        !showReport
        && saved.mode === "video"
        && saved.status === "in_progress"
        && !(item.video_session_id && item.video_session_url)
      ) {
        saved = await api.finishVideoSegment(item.id);
      }
      if (saved.mode === "video" && item.video_session_id && item.video_session_url) {
        const savedVideoSession = {
          id: item.video_session_id,
          url: item.video_session_url,
          mode: "managed_agent",
          configured: true,
          available: true,
        };
        setVideoStatus(savedVideoSession);
        window.localStorage.setItem("ai-interviewer-video", JSON.stringify(savedVideoSession));
      } else {
        window.localStorage.removeItem("ai-interviewer-video");
        setVideoStatus((current) => ({
          ...current,
          id: undefined,
          url: undefined,
          mode: current.available ? "managed_agent" : "unavailable",
        }));
      }
      setInterviewId(item.id);
      window.localStorage.setItem("ai-interviewer-interview", item.id);
      setInterview(saved);
      setMode(saved.mode);
      setRole(saved.target_role);
      setLevel(saved.experience_level);
      setTimeLimit(saved.time_limit_minutes);
      setStep(5);
      if (showReport || saved.status === "completed" || saved.status === "incomplete") {
        const savedReport = await api.getReport(item.id);
        setReport(savedReport);
        setStep(6);
      } else {
        setMessages(saved.current_question ? [{ role: "assistant", text: saved.current_question.question }] : []);
      }
      setScreen("interview");
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading(false);
    }
  };

  const retry = () => {
    window.localStorage.removeItem("ai-interviewer-interview");
    window.localStorage.removeItem("ai-interviewer-video");
    setReport(null);
    setInterviewId("");
    setInterview(null);
    setMessages([]);
    setEvaluationFailed(false);
    setEvaluationNotice("");
    setMode("video");
    setStep(4);
    setScreen("interview");
  };

  const pauseInterview = async () => {
    try {
      const saved = await api.pauseInterview(interviewId);
      setInterview(saved);
    } catch (err) { setError(err.message); }
  };

  const resumeInterview = async () => {
    try {
      const saved = await api.resumeInterview(interviewId);
      setInterview(saved);
    } catch (err) { setError(err.message); }
  };

  const retryEvaluation = async () => {
    setLoading(true);
    setError("");
    try {
      const result = await api.retryEvaluation(interviewId);
      setEvaluationFailed(false);
      setEvaluationNotice(result.evaluation?.evaluation_source === "local_fallback"
        ? "Groq evaluation is unavailable. This answer received a basic local estimate, not detailed AI feedback."
        : "");
      setInterview(result.interview);
      if (result.interview.current_question) {
        setMessages((old) => [...old, { role: "assistant", text: result.interview.current_question.question }]);
      }
    } catch (err) { setError(err.message); }
    finally { setLoading(false); }
  };

  const closeVideoSession = useCallback(async () => {
    try {
      if (videoStatus?.configured && videoStatus.id) {
        await api.endVideoSession(videoStatus.id);
      }
    } finally {
      window.localStorage.removeItem("ai-interviewer-video");
      setVideoStatus((current) => ({
        ...current,
        id: undefined,
        url: undefined,
        mode: current?.available ? "managed_agent" : "unavailable",
      }));
    }
  }, [videoStatus]);

  const textFallback = useCallback(async () => {
    setLoading(true);
    try {
      const saved = await api.finishVideoSegment(interviewId);
      window.localStorage.removeItem("ai-interviewer-video");
      setVideoStatus((current) => ({
        ...current,
        id: undefined,
        url: undefined,
        mode: current?.available ? "managed_agent" : "unavailable",
      }));
      setInterview(saved);
      setMessages(saved.current_question ? [{ role: "assistant", text: saved.current_question.question }] : []);
      setMode("text");
    } catch (err) {
      setError(`Could not finish the video segment: ${err.message}`);
    } finally {
      setLoading(false);
    }
  }, [interviewId]);

  const goToDashboard = () => {
    setError("");
    setScreen(account ? "dashboard" : "login");
  };
  const showMarketing = () => {
    setError("");
    window.sessionStorage.removeItem("ai-interviewer-start-interview");
    if (!account) {
      setScreen("login");
      return;
    }
    setMarketingPage("home");
    setScreen("marketing");
  };

  if (!authReady) {
    return <main className="account-page"><p role="status">Loading your account…</p></main>;
  }

  if (screen === "marketing") {
    return (
      <>
        <MarketingLanding
          authenticated={Boolean(account)}
          currentPage={marketingPage}
          onCreateAccount={() => { setError(""); setScreen("register"); }}
          demoLoading={false}
          error={error}
          onGoToDashboard={goToDashboard}
          onStartInterview={startInterviewFromMarketing}
          onTryDemo={startDemo}
          onNavigatePage={setMarketingPage}
          onSignIn={() => { setError(""); setScreen("login"); }}
        />
        {demoChatOpen && <DemoChat candidateId={account?.id} onClose={() => setDemoChatOpen(false)} />}
      </>
    );
  }
  if (screen === "login" || screen === "register") {
    return (
      <>
      <AccountAccess
        error={error}
        loading={loading}
        mode={screen}
        onBack={showMarketing}
        onTryDemo={startDemo}
        onSubmit={(payload) => submitAccountAccess(payload, screen)}
        onSwitchMode={() => {
          setError("");
          setScreen(screen === "login" ? "register" : "login");
        }}
      />
      {demoChatOpen && <DemoChat candidateId={account?.id} onClose={() => setDemoChatOpen(false)} />}
      </>
    );
  }
  if (screen === "dashboard" && account) {
    return (
      <>
      <Dashboard
        account={account}
        onOpenPriya={() => setDemoChatOpen(true)}
        actionError={error}
        onShowHome={showMarketing}
        onContinueInterview={(item) => openInterviewFromDashboard(item)}
        onDeleteAccount={deleteAccount}
        onLogout={logout}
        onReviewReport={(item) => openInterviewFromDashboard(item, true)}
        onNavigatePage={(page) => {
          setMarketingPage(page);
          setScreen("marketing");
        }}
        onStartInterview={startNewInterview}
        refreshToken={dashboardRefresh}
        actionLoading={loading}
      />
        {demoChatOpen && <DemoChat candidateId={account.id} onClose={() => setDemoChatOpen(false)} />}
      </>
    );
  }

  return (
    <div className="app-shell">
      {step > 0 && step < 6 && (
        <header className="topbar">
          <div className="brand"><span className="topbar-brand-mark"><BrandMark /></span> AI Interviewer</div>
          <Progress step={step} />
          <div className="topbar-account-nav">
            {account && <button type="button" onClick={goToDashboard}>Dashboard</button>}
            {account && <button disabled={loading} type="button" onClick={logout}>Sign out</button>}
          </div>
        </header>
      )}
      {error && <div className="global-error">{error}</div>}
      {step === 0 && <Landing onStart={() => setStep(1)} />}
      {step === 1 && <Details name={name} nameReadOnly={Boolean(account)} setName={setName} role={role} setRole={setRole} level={level} setLevel={setLevel} consent={consent} setConsent={setConsent} onContinue={continueDetails} />}
      {step === 2 && <ResumeUpload file={file} setFile={setFile} loading={loading} error={error} onUpload={uploadResume} onSkip={continueWithoutResume} />}
      {step === 3 && <ResumeReview profile={profile} setProfile={setProfile} onContinue={continueReview} />}
      {step === 4 && <InterviewSetup timeLimit={timeLimit} setTimeLimit={setTimeLimit} mode={mode} setMode={setMode} videoStatus={videoStatus} loading={loading} onStart={startInterview} />}
      {step === 5 && <InterviewRoom interview={interview} messages={messages} onSubmit={submitAnswer} onEnd={finishInterview} loading={loading} mode={mode} videoStatus={videoStatus} onTextFallback={textFallback} onPause={pauseInterview} onResume={resumeInterview} evaluationFailed={evaluationFailed} evaluationNotice={evaluationNotice} onRetryEvaluation={retryEvaluation} />}
      {step === 6 && <Results report={report} onRetry={retry} onDelete={deleteInterviewData} onDashboard={goToDashboard} />}
    </div>
  );
}
