import { useEffect, useRef, useState } from "react";
import "./MarketingLanding.css";
import BrandMark from "../components/BrandMark";

const icons = {
  resume: (
    <>
      <path d="M13 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z" />
      <path d="M13 2v7h7M8 13h8M8 17h8" />
    </>
  ),
  questions: (
    <>
      <path d="M12 3a9 9 0 1 0 9 9 9.2 9.2 0 0 0-1.1-4.3" />
      <path d="M12 7v5l3 2M17 3v4M15 5h4" />
    </>
  ),
  video: (
    <>
      <rect x="3" y="6" width="13" height="12" rx="2" />
      <path d="m16 10 5-3v10l-5-3z" />
    </>
  ),
  feedback: (
    <>
      <path d="m12 3 2.7 5.5 6.1.9-4.4 4.3 1 6.1-5.4-2.9-5.4 2.9 1-6.1-4.4-4.3 6.1-.9z" />
    </>
  ),
  roadmap: (
    <>
      <circle cx="5" cy="6" r="2" />
      <circle cx="19" cy="18" r="2" />
      <path d="M7 6h4a3 3 0 0 1 3 3v6a3 3 0 0 0 3 3h0M5 8v8" />
      <path d="m3 14 2 2 2-2" />
    </>
  ),
  target: (
    <>
      <circle cx="12" cy="12" r="9" />
      <circle cx="12" cy="12" r="5" />
      <circle cx="12" cy="12" r="1" />
    </>
  ),
  chart: (
    <>
      <path d="M4 19V5M4 19h17" />
      <path d="m7 15 4-4 3 2 6-7" />
    </>
  ),
  sliders: (
    <>
      <path d="M4 21v-7M4 10V3M12 21v-9M12 8V3M20 21v-5M20 12V3" />
      <path d="M2 14h4M10 8h4M18 16h4" />
    </>
  ),
  chat: (
    <>
      <path d="M21 11.5a8.4 8.4 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.4 8.4 0 0 1-3.8-.9L3 21l1.9-5.7a8.4 8.4 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.4 8.4 0 0 1 3.8-.9h.5a8.5 8.5 0 0 1 8 8z" />
    </>
  ),
  spark: (
    <>
      <path d="m12 3 1.9 5.8L20 11l-6.1 2.2L12 19l-1.9-5.8L4 11l6.1-2.2z" />
      <path d="m19 14 1.1 2.9L23 18l-2.9 1.1L19 22l-1.1-2.9L15 18l2.9-1.1zM5 2l.8 2.2L8 5l-2.2.8L5 8l-.8-2.2L2 5l2.2-.8z" />
    </>
  ),
  arrow: <path d="M5 12h14m-6-6 6 6-6 6" />,
};

function Icon({ name, className = "" }) {
  return (
    <svg
      aria-hidden="true"
      className={className}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.7"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      {icons[name]}
    </svg>
  );
}

const benefits = [
  { icon: "resume", label: "Personalised to your resume" },
  { icon: "questions", label: "Role-focused questions" },
  { icon: "feedback", label: "Answer-by-answer feedback" },
  { icon: "roadmap", label: "Practical next steps" },
];

const steps = [
  {
    number: "01",
    icon: "resume",
    title: "Upload your resume",
    text: "Upload a PDF and let AI organise your skills, education, projects, and experience.",
  },
  {
    number: "02",
    icon: "sliders",
    title: "Set your interview",
    text: "Choose your target role, select a session time limit, and pick text or video practice.",
  },
  {
    number: "03",
    icon: "video",
    title: "Meet your interviewer",
    text: "Practise with questions shaped around your resume and the role you want.",
  },
  {
    number: "04",
    icon: "chart",
    title: "Review your feedback",
    text: "See your practice score, strengths, improvement areas, and feedback for each answer.",
  },
];

const features = [
  {
    icon: "resume",
    title: "Resume-aware questions",
    text: "Practise discussing the projects, skills, and experience in your own resume.",
  },
  {
    icon: "video",
    title: "Video interview practice",
    text: "Build confidence in a more realistic, face-to-face interview setting.",
  },
  {
    icon: "chat",
    title: "Text-based interviews",
    text: "Take your time, structure your thoughts, and practise through chat.",
  },
  {
    icon: "questions",
    title: "Flexible session length",
    text: "Choose a 10-, 15-, 20-, or 30-minute session. The interviewer keeps asking relevant questions until time runs out.",
  },
  {
    icon: "feedback",
    title: "Useful answer feedback",
    text: "Understand what came across well and what you could make more specific.",
  },
  {
    icon: "roadmap",
    title: "Clearer next steps",
    text: "Turn your practice results into focused areas to work on before your next interview.",
  },
];

const faqs = [
  {
    question: "What is AI Interviewer?",
    answer:
      "AI Interviewer is a mock interview platform that helps students and job seekers practise for interviews based on their resume and target role.",
  },
  {
    question: "How does an interview work?",
    answer:
      "Enter your details, optionally upload a resume, choose your session length and mode, then answer questions selected for your practice session.",
  },
  {
    question: "Can I choose between video and text interviews?",
    answer:
      "Yes. Choose text-based practice or video practice. Video availability depends on the configured avatar provider and your browser permissions.",
  },
  {
    question: "How long can an interview session be?",
    answer:
      "Choose a 10-, 15-, 20-, or 30-minute session. The interviewer continues with relevant questions until time runs out, and you can end early.",
  },
  {
    question: "Will I receive feedback after the interview?",
    answer:
      "Yes. You can review a practice score, strengths, improvement areas, and feedback for your submitted answers.",
  },
  {
    question: "Do I need to prepare questions before starting?",
    answer:
      "No. The app prepares interview questions using your target role and, if provided, your resume profile.",
  },
  {
    question: "Is this a replacement for a real interview?",
    answer:
      "No. It is a practice tool to help you prepare and build confidence before real interviews.",
  },
];

export default function MarketingLanding({
  currentPage = "home",
  onNavigatePage,
  onGoToDashboard,
  onStartInterview,
  onTryDemo,
  onSignIn,
  onCreateAccount,
  authenticated = false,
  demoLoading = false,
  error = "",
}) {
  const [menuOpen, setMenuOpen] = useState(false);
  const pageRef = useRef(null);

  useEffect(() => {
    const page = pageRef.current;
    if (!page) return undefined;
    const elements = page.querySelectorAll("[data-reveal]");
    if (!("IntersectionObserver" in window)) {
      elements.forEach((element) => element.classList.add("is-visible"));
      return undefined;
    }

    const observer = new IntersectionObserver((entries, currentObserver) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          currentObserver.unobserve(entry.target);
        }
      });
    }, { rootMargin: "0px 0px -32px 0px", threshold: 0.08 });
    elements.forEach((element) => observer.observe(element));
    return () => observer.disconnect();
  }, [currentPage]);

  const navigatePage = (event, page) => {
    event.preventDefault();
    setMenuOpen(false);
    window.scrollTo(0, 0);
    onNavigatePage(page);
  };

  const openDashboard = () => {
    setMenuOpen(false);
    window.scrollTo(0, 0);
    onGoToDashboard();
  };

  const startInterview = () => {
    setMenuOpen(false);
    window.scrollTo(0, 0);
    onStartInterview();
  };

  return (
    <div className="marketing-page" ref={pageRef}>
      <a className="marketing-skip-link" href="#marketing-main">Skip to content</a>
      <header className="marketing-header">
        <a className="marketing-brand" href="/home" onClick={(event) => navigatePage(event, "home")} aria-label="AI Interviewer home">
          <span className="marketing-brand-mark"><BrandMark /></span>
          <span className="marketing-brand-copy">
            <strong>AI Interviewer</strong>
            <small>Your AI-powered interview coach</small>
          </span>
        </a>
        {!authenticated && (
          <button className="marketing-mobile-signin" type="button" onClick={() => onSignIn()}>
            Log in
          </button>
        )}
        <button
          className="marketing-menu-toggle"
          type="button"
          aria-label={menuOpen ? "Close navigation menu" : "Open navigation menu"}
          aria-expanded={menuOpen}
          aria-controls="marketing-navigation"
          onClick={() => setMenuOpen((open) => !open)}
        >
          <span />
          <span />
          <span />
        </button>
        <nav id="marketing-navigation" className={`marketing-nav${menuOpen ? " is-open" : ""}`} aria-label="Main navigation">
          <a aria-current={currentPage === "home" ? "page" : undefined} href="/home" onClick={(event) => navigatePage(event, "home")}>Home</a>
          <a aria-current={currentPage === "how" ? "page" : undefined} href="/how-it-works" onClick={(event) => navigatePage(event, "how")}>How it works</a>
          <a aria-current={currentPage === "features" ? "page" : undefined} href="/features" onClick={(event) => navigatePage(event, "features")}>Features</a>
          <a aria-current={currentPage === "why" ? "page" : undefined} href="/why-ai-interviewer" onClick={(event) => navigatePage(event, "why")}>Why AI Interviewer</a>
          <a aria-current={currentPage === "faq" ? "page" : undefined} href="/faq" onClick={(event) => navigatePage(event, "faq")}>FAQ</a>
          {!authenticated && (
            <button className="marketing-nav-signin" type="button" onClick={() => { setMenuOpen(false); onSignIn(); }}>
              Log in
            </button>
          )}
          <button
            className="marketing-button marketing-button-primary marketing-nav-cta"
            type="button"
            onClick={() => {
              setMenuOpen(false);
              if (authenticated) openDashboard();
              else onCreateAccount();
            }}
          >
            {authenticated ? "Profile" : "Create account"} <Icon name="arrow" />
          </button>
        </nav>
      </header>

      <main id="marketing-main">
        {currentPage === "home" && (
          <>
        <section className="marketing-hero marketing-container" id="home">
          <div className="marketing-hero-copy" data-reveal>
            <p className="marketing-eyebrow"><span /> AI-powered interview preparation</p>
            <h1>Your next interview <span>starts here.</span></h1>
            <p className="marketing-hero-lede">
              Turn interview anxiety into confidence. Practise with an AI interviewer, get personalised feedback, and prepare smarter for the role you want.
            </p>
            <div className="marketing-hero-actions">
              <button className="marketing-button marketing-button-primary" type="button" onClick={startInterview}>
                Start your mock interview <Icon name="arrow" />
              </button>
              {!authenticated && (
                <button
                  className="marketing-button marketing-button-secondary"
                  disabled={demoLoading}
                  type="button"
                  onClick={onTryDemo}
                >
                  {demoLoading ? "Opening Priya…" : "Chat with Priya"}
                </button>
              )}
              <a className="marketing-button marketing-button-secondary" href="/how-it-works" onClick={(event) => navigatePage(event, "how")}>
                Explore how it works
              </a>
            </div>
            {!authenticated && (
              <p className="marketing-account-prompt">
                Already have an account?{" "}
                <button type="button" onClick={onSignIn}>Log in</button>
                <span aria-hidden="true"> · </span>
                <button type="button" onClick={onCreateAccount}>Create an account</button>
              </p>
            )}
            {error && <div className="marketing-error" role="alert">{error}</div>}
            <div className="marketing-proof-points">
              <span><Icon name="resume" /> Resume-aware</span>
              <span><Icon name="feedback" /> Personalised feedback</span>
              <span><Icon name="video" /> Video or text</span>
            </div>
          </div>

          <div className="marketing-hero-visual" aria-label="Illustrative AI interview product preview" data-reveal data-reveal-delay="1">
            <div className="marketing-visual-orbit marketing-visual-orbit-one" />
            <div className="marketing-visual-orbit marketing-visual-orbit-two" />
            <div className="marketing-interview-preview">
              <div className="marketing-preview-topbar">
                <div className="marketing-window-dots"><i /><i /><i /></div>
                <span>Practice interview</span>
                <span className="marketing-live-badge"><i /> LIVE</span>
              </div>
              <div className="marketing-preview-video">
                <div className="marketing-preview-avatar">
                  <div className="marketing-avatar-halo"><span>AI</span></div>
                  <span className="marketing-avatar-label">Your AI interviewer</span>
                </div>
                <div className="marketing-preview-caption">A calm space to practise and improve.</div>
              </div>
              <div className="marketing-preview-content">
                <div className="marketing-preview-meta">
                  <span>QUESTION 2 OF 5</span>
                  <span className="marketing-preview-timer"><Icon name="questions" /> 04:32</span>
                </div>
                <p>Tell me about a project where you had to solve a challenging problem.</p>
                <div className="marketing-preview-progress"><span /></div>
                <div className="marketing-preview-footer">
                  <span><i /> Interview in progress</span>
                  <span className="marketing-mic-icon"><span /><span /><span /><span /><span /></span>
                </div>
              </div>
            </div>
            <div className="marketing-score-float">
              <div className="marketing-score-float-heading">
                <span className="marketing-score-icon"><Icon name="chart" /></span>
                <span><strong>Practice scorecard</strong><small>Illustrative preview</small></span>
              </div>
              <div className="marketing-score-overview">
                <div className="marketing-score-ring"><span>85<small>/100</small></span></div>
                <div><strong>Strong start</strong><small>Keep building your confidence</small></div>
              </div>
              <div className="marketing-score-row"><span>Communication</span><strong>Strong</strong></div>
              <div className="marketing-score-row"><span>Technical skills</span><strong>Good</strong></div>
              <div className="marketing-score-footer"><Icon name="spark" /> 2 areas to improve</div>
            </div>
            <span className="marketing-visual-note">Sample interface · not a real candidate result</span>
          </div>
        </section>

        <section className="marketing-benefit-strip" aria-label="Platform benefits">
          <div className="marketing-container marketing-benefit-grid">
            {benefits.map((benefit, index) => (
              <div className="marketing-benefit" data-reveal data-reveal-delay={index} key={benefit.label}>
                <Icon name={benefit.icon} />
                <span>{benefit.label}</span>
              </div>
            ))}
          </div>
        </section>
          </>
        )}

        {currentPage === "how" && (
        <section className="marketing-section marketing-container" id="how-it-works">
          <div className="marketing-section-heading">
            <p className="marketing-eyebrow">A simple process</p>
            <h2>From resume to interview-ready in <span>4 simple steps.</span></h2>
            <p>Everything you need to practise, understand your answers, and improve your interview performance.</p>
          </div>
          <div className="marketing-steps-grid">
            {steps.map((step, index) => (
              <article className="marketing-step-card" data-reveal data-reveal-delay={index} key={step.number}>
                <div className="marketing-step-card-top">
                  <span className="marketing-step-number">{step.number}</span>
                  <span className="marketing-icon-box"><Icon name={step.icon} /></span>
                </div>
                <h3>{step.title}</h3>
                <p>{step.text}</p>
              </article>
            ))}
          </div>
        </section>
        )}

        {currentPage === "features" && (
          <>
        <section className="marketing-section marketing-section-tint" id="features">
          <div className="marketing-container">
            <div className="marketing-section-heading">
              <p className="marketing-eyebrow">Made for meaningful practice</p>
              <h2>Everything you need to <span>interview better.</span></h2>
              <p>More than practice questions: get focused insight that helps you become interview-ready.</p>
            </div>
            <div className="marketing-features-grid">
              {features.map((feature, index) => (
                <article className="marketing-feature-card" data-reveal data-reveal-delay={index % 3} key={feature.title}>
                  <span className="marketing-icon-box"><Icon name={feature.icon} /></span>
                  <h3>{feature.title}</h3>
                  <p>{feature.text}</p>
                </article>
              ))}
            </div>
          </div>
        </section>

        <section className="marketing-section marketing-score-section marketing-container" id="scorecard">
          <div className="marketing-score-copy" data-reveal>
            <p className="marketing-eyebrow">Feedback that moves you forward</p>
            <h2>Don’t just finish an interview. <span>Learn from it.</span></h2>
            <p>Every practice session gives you a clearer view of what went well and what you can strengthen for next time.</p>
            <ul className="marketing-check-list">
              <li><Icon name="target" /> A practice performance score</li>
              <li><Icon name="feedback" /> Feedback for your answers</li>
              <li><Icon name="spark" /> Strengths and improvement areas</li>
              <li><Icon name="roadmap" /> Actionable ways to keep practising</li>
            </ul>
            <button className="marketing-button marketing-button-primary" type="button" onClick={startInterview}>
              Experience your first interview <Icon name="arrow" />
            </button>
          </div>
          <div className="marketing-scorecard-preview" data-reveal data-reveal-delay="1">
            <div className="marketing-scorecard-top">
              <div><span className="marketing-preview-label">SAMPLE PRACTICE REPORT</span><h3>Your interview snapshot</h3></div>
              <span className="marketing-sample-pill">Illustrative</span>
            </div>
            <div className="marketing-scorecard-summary">
              <div className="marketing-big-score"><strong>85</strong><span>out of 100</span></div>
              <div className="marketing-scorecard-bars">
                <div><span>Communication</span><b>88%</b><i><em style={{ width: "88%" }} /></i></div>
                <div><span>Technical knowledge</span><b>82%</b><i><em style={{ width: "82%" }} /></i></div>
                <div><span>Answer quality</span><b>85%</b><i><em style={{ width: "85%" }} /></i></div>
              </div>
            </div>
            <div className="marketing-sample-feedback">
              <span className="marketing-feedback-mark"><Icon name="feedback" /></span>
              <div><span className="marketing-preview-label">ANSWER FEEDBACK</span><p>Use a specific example to make your reasoning even clearer.</p></div>
            </div>
            <div className="marketing-scorecard-bottom">
              <div><span className="marketing-preview-label">SKILLS TO PRACTISE</span><p><span>System design</span><span>Testing</span></p></div>
              <div><span className="marketing-preview-label">A NEXT PROJECT IDEA</span><p>Build a REST API job portal with Java and Spring Boot.</p></div>
            </div>
            <p className="marketing-scorecard-disclaimer">Static illustrative preview — sample skill gaps and project ideas are not generated by the current interview report.</p>
          </div>
        </section>
          </>
        )}

        {currentPage === "why" && (
          <>
        <section className="marketing-section marketing-why-section" id="why-ai-interviewer">
          <div className="marketing-container">
            <div className="marketing-section-heading">
              <p className="marketing-eyebrow">Practice with purpose</p>
              <h2>Improve with <span>every attempt.</span></h2>
              <p>Build interview confidence through relevant practice and feedback you can act on.</p>
            </div>
            <div className="marketing-why-grid">
              <article data-reveal data-reveal-delay="0"><span className="marketing-why-icon"><Icon name="target" /></span><h3>Personalised practice</h3><p>Your resume and target role help make each practice session relevant to your goals.</p></article>
              <article data-reveal data-reveal-delay="1"><span className="marketing-why-icon"><Icon name="feedback" /></span><h3>Honest, actionable feedback</h3><p>Understand the quality of your answers and find a practical way to improve them.</p></article>
              <article data-reveal data-reveal-delay="2"><span className="marketing-why-icon"><Icon name="roadmap" /></span><h3>A clearer next step</h3><p>Focus your preparation on the skills, examples, and ideas you want to strengthen.</p></article>
            </div>
          </div>
        </section>

        <section className="marketing-section marketing-container" id="interview-modes">
          <div className="marketing-section-heading">
            <p className="marketing-eyebrow">Your practice, your way</p>
            <h2>Choose how you want to <span>practise.</span></h2>
            <p>Start in the mode that feels right for you. You can return and try the other format anytime.</p>
          </div>
          <div className="marketing-modes-grid">
            <article className="marketing-mode-card marketing-mode-video" data-reveal>
              <span className="marketing-icon-box"><Icon name="video" /></span>
              <span className="marketing-mode-kicker">MORE REALISTIC PRACTICE</span>
              <h3>Video interview</h3>
              <p>Practise speaking through a face-to-face style interview experience.</p>
              <ul><li>AI interviewer/avatar experience when configured</li><li>Build confidence speaking your answers</li><li>Practise for in-person scenarios</li></ul>
              <button className="marketing-button marketing-button-primary" type="button" onClick={startInterview}>Try video interview <Icon name="arrow" /></button>
            </article>
            <article className="marketing-mode-card" data-reveal data-reveal-delay="1">
              <span className="marketing-icon-box"><Icon name="chat" /></span>
              <span className="marketing-mode-kicker">THOUGHTFUL, FLEXIBLE PRACTICE</span>
              <h3>Text interview</h3>
              <p>Take a moment to structure your thoughts and practise at your own pace.</p>
              <ul><li>Answer in a familiar chat format</li><li>Focus on clear, organised responses</li><li>Practise technical and behavioural topics</li></ul>
              <button className="marketing-button marketing-button-secondary" type="button" onClick={startInterview}>Try text interview <Icon name="arrow" /></button>
            </article>
          </div>
        </section>
          </>
        )}

        {currentPage === "faq" && (
        <section className="marketing-section marketing-faq-section" id="faq">
          <div className="marketing-container marketing-faq-layout">
            <div className="marketing-faq-intro" data-reveal>
              <p className="marketing-eyebrow">Good questions</p>
              <h2>Frequently asked <span>questions.</span></h2>
              <p>Everything you need to know before your first practice session.</p>
              <button className="marketing-text-link" type="button" onClick={openDashboard}>Ready to begin? Go to the dashboard <Icon name="arrow" /></button>
            </div>
            <div className="marketing-faq-list">
              {faqs.map((faq, index) => (
                <details className="marketing-faq-item" data-reveal data-reveal-delay={index % 4} key={faq.question} open={index === 0}>
                  <summary>{faq.question}<span aria-hidden="true">+</span></summary>
                  <p>{faq.answer}</p>
                </details>
              ))}
            </div>
          </div>
        </section>
        )}

        <section className="marketing-final-cta">
          <div className="marketing-container marketing-final-cta-inner" data-reveal>
            <span className="marketing-final-icon"><Icon name="spark" /></span>
            <p className="marketing-eyebrow">Your next step starts now</p>
            <h2>Your dream job deserves <span>your best interview.</span></h2>
            <p>Start practising, discover what you do well, and prepare with more confidence.</p>
            <button className="marketing-button marketing-button-light" type="button" onClick={startInterview}>
              Start your AI interview <Icon name="arrow" />
            </button>
            <small>Choose your role. Upload your resume. Practise one answer at a time.</small>
          </div>
        </section>
      </main>

      <footer className="marketing-footer">
        <div className="marketing-container marketing-footer-main">
          <div className="marketing-footer-about">
            <a className="marketing-brand" href="/home" onClick={(event) => navigatePage(event, "home")} aria-label="AI Interviewer home">
              <span className="marketing-brand-mark"><BrandMark /></span>
              <span className="marketing-brand-copy"><strong>AI Interviewer</strong></span>
            </a>
            <p>Helping students and job seekers prepare smarter with AI-powered interview practice.</p>
          </div>
          <div className="marketing-footer-links">
            <strong>Explore</strong>
            <a href="/home" onClick={(event) => navigatePage(event, "home")}>Home</a>
            <a href="/how-it-works" onClick={(event) => navigatePage(event, "how")}>How it works</a>
            <a href="/features" onClick={(event) => navigatePage(event, "features")}>Features</a>
            <a href="/why-ai-interviewer" onClick={(event) => navigatePage(event, "why")}>Why AI Interviewer</a>
            <a href="/faq" onClick={(event) => navigatePage(event, "faq")}>FAQ</a>
          </div>
          <div className="marketing-footer-dashboard">
            <strong>Ready to practise?</strong>
            <p>Open the existing interview application to get started.</p>
            <button className="marketing-text-link" type="button" onClick={openDashboard}>Go to dashboard <Icon name="arrow" /></button>
          </div>
        </div>
        <div className="marketing-container marketing-footer-bottom">
          <span>© 2026 AI Interviewer. All rights reserved.</span>
          <span>Practice estimate · Not a hiring recommendation</span>
        </div>
      </footer>
    </div>
  );
}
