export default function Landing({ onStart }) {
  return (
    <main className="landing">
      <div className="brand-mark">AI</div>
      <section>
        <p className="eyebrow">Resume-aware practice</p>
        <h1>Practice interviews.<br /><em>Build confidence.</em></h1>
        <p className="lede">A thoughtful mock interview tailored to your resume and target role. Get practical, evidence-based coaching—not a hiring decision.</p>
        <button className="primary" onClick={onStart}>Start mock interview <span>→</span></button>
        <small>Practice estimate · 30-day retention · No appearance or personality scoring</small>
      </section>
    </main>
  );
}
