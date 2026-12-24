import PrivacyNotice from "../components/PrivacyNotice";

export default function Details({ name, setName, role, setRole, level, setLevel, consent, setConsent, nameReadOnly = false, onContinue }) {
  return (
    <main className="page narrow">
      <p className="eyebrow">Candidate details</p>
      <h2>Let’s personalise your interview</h2>
      <label><span>Display name</span><input value={name} maxLength={100} readOnly={nameReadOnly} onChange={(e) => setName(e.target.value)} placeholder="Your name" /></label>
      <label><span>Target role</span><input value={role} maxLength={200} onChange={(e) => setRole(e.target.value)} placeholder="e.g. Junior Python Developer" /></label>
      <label><span>Experience level</span><select value={level} onChange={(e) => setLevel(e.target.value)}><option value="fresher">Fresher</option><option value="entry_level">Entry-level</option><option value="experienced">Experienced</option></select></label>
      <PrivacyNotice consent={consent} setConsent={setConsent} />
      <button className="primary" disabled={!name.trim() || !role.trim() || !consent} onClick={onContinue}>Continue</button>
    </main>
  );
}
