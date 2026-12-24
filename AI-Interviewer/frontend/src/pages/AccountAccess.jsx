import { useState } from "react";
import "./Account.css";
import BrandMark from "../components/BrandMark";

function PasswordVisibilityIcon({ visible }) {
  return (
    <svg aria-hidden="true" focusable="false" viewBox="0 0 24 24">
      <path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12Z" />
      <circle cx="12" cy="12" r="3" />
      {!visible && <path d="m3 3 18 18" />}
    </svg>
  );
}

export default function AccountAccess({
  mode,
  loading,
  error,
  onSubmit,
  onSwitchMode,
  onBack,
  onTryDemo,
  demoLoading,
}) {
  const isRegister = mode === "register";
  const [displayName, setDisplayName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [confirmPasswordError, setConfirmPasswordError] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [privacyAcknowledged, setPrivacyAcknowledged] = useState(false);

  const submit = (event) => {
    event.preventDefault();
    if (isRegister && password !== confirmPassword) {
      setConfirmPasswordError("Password doesn't match.");
      return;
    }
    setConfirmPasswordError("");
    onSubmit(isRegister
      ? {
          display_name: displayName.trim(),
          email: email.trim(),
          password,
          privacy_acknowledged: privacyAcknowledged,
        }
      : { email: email.trim(), password });
  };

  return (
    <main className="account-page">
      <header className="account-header">
        <button className="account-brand" type="button" onClick={onBack}>
          <span className="account-brand-mark"><BrandMark /></span>
          <span>AI Interviewer</span>
        </button>
      </header>

      <div className="account-layout">
        <aside className="account-promo-panel">
          <span className="account-promo-kicker">PRACTICE WITH PURPOSE</span>
          <h2>Show up ready for what’s next.</h2>
          <p>Build confidence with thoughtful interview practice tailored to the role you want.</p>
          <ul>
            <li>Role-specific interview questions</li>
            <li>Clear feedback after every answer</li>
            <li>Your practice history, saved privately</li>
          </ul>
          <div className="account-promo-note">
            <span aria-hidden="true" />
            A private practice space, built around your progress.
          </div>
        </aside>

        <section className="account-card" aria-labelledby="account-title">
          <div className="account-card-intro">
            <span className="account-eyebrow">YOUR INTERVIEW PRACTICE SPACE</span>
            <h1 id="account-title">{isRegister ? "Create your account" : "Welcome back"}</h1>
            <p>
              {isRegister
                ? "Save your practice sessions and return to your interview feedback."
                : "Log in to continue practising and review your interview history."}
            </p>
          </div>

          <form className="account-form" onSubmit={submit}>
            {isRegister && (
              <label>
                <span>Full name</span>
                <input
                  autoComplete="name"
                  maxLength={100}
                  onChange={(event) => setDisplayName(event.target.value)}
                  required
                  value={displayName}
                />
              </label>
            )}
            <label>
              <span>Email address</span>
              <input
                autoComplete="email"
                onChange={(event) => setEmail(event.target.value)}
                required
                type="email"
                value={email}
              />
            </label>
            <label>
              <span>Password</span>
              <div className="account-password-field">
                <input
                  autoComplete={isRegister ? "new-password" : "current-password"}
                  maxLength={128}
                  minLength={isRegister ? 8 : 1}
                  onChange={(event) => {
                    setPassword(event.target.value);
                    setConfirmPasswordError("");
                  }}
                  pattern={isRegister ? "[A-Z].*" : undefined}
                  required
                  type={showPassword ? "text" : "password"}
                  title={isRegister ? "Password must start with an uppercase letter." : undefined}
                  value={password}
                />
                <button
                  aria-label={showPassword ? "Hide password" : "Show password"}
                  aria-pressed={showPassword}
                  className="account-password-toggle"
                  onClick={() => setShowPassword((visible) => !visible)}
                  type="button"
                >
                  <PasswordVisibilityIcon visible={showPassword} />
                </button>
              </div>
              {isRegister && <small>Start with an uppercase letter and use at least 8 characters.</small>}
            </label>
            {isRegister && (
              <label>
                <span>Confirm password</span>
                <div className="account-password-field">
                  <input
                    autoComplete="new-password"
                    maxLength={128}
                    minLength={8}
                    onChange={(event) => {
                      setConfirmPassword(event.target.value);
                      setConfirmPasswordError("");
                    }}
                    required
                    type={showConfirmPassword ? "text" : "password"}
                    value={confirmPassword}
                  />
                  <button
                    aria-label={showConfirmPassword ? "Hide confirm password" : "Show confirm password"}
                    aria-pressed={showConfirmPassword}
                    className="account-password-toggle"
                    onClick={() => setShowConfirmPassword((visible) => !visible)}
                    type="button"
                  >
                    <PasswordVisibilityIcon visible={showConfirmPassword} />
                  </button>
                </div>
              </label>
            )}
            {isRegister && (
              <label className="account-consent">
                <input
                  checked={privacyAcknowledged}
                  onChange={(event) => setPrivacyAcknowledged(event.target.checked)}
                  required
                  type="checkbox"
                />
                <span>
                  I understand this is a practice tool and agree to the privacy notice. My interview data is retained for up to 30 days.
                </span>
              </label>
            )}
            {(error || confirmPasswordError) && (
              <div className="account-error" role="alert">{confirmPasswordError || error}</div>
            )}
            <button className="account-submit" disabled={loading} type="submit">
              {loading ? "Please wait…" : isRegister ? "Create account" : "Log in"}
            </button>
          </form>

          {!isRegister && onTryDemo && (
            <div className="account-demo-section">
              <span>Just looking around?</span>
              <button className="account-demo" disabled={demoLoading} onClick={onTryDemo} type="button">
                {demoLoading ? "Opening Priya…" : "Try Demo"}
              </button>
              <small>Try Priya without creating an account. Interviews, reports, resume tools, and other features require registration.</small>
            </div>
          )}

          <p className="account-switch">
            {isRegister ? "Already have an account?" : "New to AI Interviewer?"}{" "}
            <button type="button" onClick={onSwitchMode}>
              {isRegister ? "Log in" : "Create an account"}
            </button>
          </p>
          <p className="account-security-note">Passwords are stored as salted PBKDF2-SHA256 hashes, never as plain text.</p>
        </section>
      </div>
    </main>
  );
}
