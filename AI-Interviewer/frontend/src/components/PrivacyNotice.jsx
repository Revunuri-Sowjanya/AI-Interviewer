export default function PrivacyNotice({ consent, setConsent }) {
  return (
    <label className="privacy-card">
      <input type="checkbox" checked={consent} onChange={(event) => setConsent(event.target.checked)} />
      <span>
        I understand this is practice only. Resume text and answers may be processed by Groq and stored for up to 30 days.
        For video interviews, Beyond Presence processes live audio and the generated interview questions to run the avatar conversation; the conversation transcript is retrieved for answer evaluation by Groq. This app does not store raw recordings. Provider retention policies may apply. No facial or personality analysis is performed.
      </span>
    </label>
  );
}
