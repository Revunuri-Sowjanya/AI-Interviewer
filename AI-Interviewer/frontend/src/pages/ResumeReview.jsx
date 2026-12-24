import ResumeEditor from "../components/ResumeEditor";
export default function ResumeReview({ profile, setProfile, onContinue }) {
  return (
    <main className="page">
      <p className="eyebrow">Extracted profile</p>
      <h2>Review before the interview</h2>
      <p className="lede">Correct anything the parser missed. Resume details are not assumed to be factual claims.</p>
      <ResumeEditor profile={profile} setProfile={setProfile} />
      <button className="primary" onClick={onContinue}>Continue to setup</button>
    </main>
  );
}
