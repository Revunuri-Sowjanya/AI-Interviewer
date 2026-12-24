import ScoreRing from "../components/ScoreRing";

export default function Results({ report, onRetry, onDelete, onDashboard }) {
  if (!report) return null;
  return (
    <main className="page results">
      <div className="results-head">
        <div><p className="eyebrow">Practice report</p><h2>{report.completion_status === "incomplete" ? "Partial interview report" : "Interview complete"}</h2><p>{report.candidate_name} · {report.target_role} · {report.mode} mode</p></div>
        {report.overall_score !== null && report.overall_score !== undefined
          ? <ScoreRing score={report.overall_score} />
          : <div className="score-unavailable">Not enough evaluated answers for an overall score</div>}
      </div>
      {report.overall_score !== null && report.overall_score !== undefined && <p className="practice-label">Practice estimate — not a hiring recommendation</p>}
      <section className="category-grid">
        {Object.entries(report.category_scores || {}).map(([category, data]) => (
          <article key={category}>
            <span>{category.replaceAll("_", " ")}</span>
            {data.status === "not_assessed" ? <strong>Not assessed</strong> : <><strong>{data.score}/5</strong><div><i style={{ width: `${data.score * 20}%` }} /></div></>}
          </article>
        ))}
      </section>
      <section className="feedback-grid">
        <article><h3>Strengths</h3>{(report.strengths || []).length ? <ul>{report.strengths.map((item, i) => <li key={i}>{item}</li>)}</ul> : <p>No clear strengths demonstrated in the submitted answers.</p>}</article>
        <article><h3>Improve next</h3>{(report.improvements || []).length ? <ul>{report.improvements.map((item, i) => <li key={i}>{item}</li>)}</ul> : <p>Add more specific examples and reasoning.</p>}</article>
      </section>
      <section>
        <h3>Recommended practice</h3>
        {(report.recommendations || []).map((item, i) => <p key={i} className="recommendation"><b>Q{item.question_number}.</b> {item.suggested_framework}</p>)}
      </section>
      {report.question_feedback?.length > 0 && (
        <section>
          <h3>Question-by-question feedback</h3>
          {report.question_feedback.map((item, i) => (
            <article key={item.question_id} className="question-feedback">
              <p><b>Q{i + 1}.</b> {item.question}</p>
              <p><b>Your answer:</b> {item.answer}</p>
              {item.score !== null ? <p><b>Score:</b> {item.score}/5 — {item.evidence}</p> : <p><b>Not assessed</b></p>}
              {item.evaluation_source === "local_fallback" && <p className="notice">Local fallback estimate — AI evaluation was unavailable.</p>}
            </article>
          ))}
        </section>
      )}
      <div className="button-row">
        <button className="secondary" onClick={() => window.print()}>Print / download</button>
        <button className="secondary danger" onClick={onDelete}>Delete this interview</button>
        <button className="primary" onClick={onRetry}>Retry interview</button>
        <button className="secondary" onClick={onDashboard}>Back to dashboard</button>
      </div>
    </main>
  );
}
