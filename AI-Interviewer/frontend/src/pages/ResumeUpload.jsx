export default function ResumeUpload({ file, setFile, loading, error, onUpload, onSkip }) {
  return (
    <main className="page narrow">
      <p className="eyebrow">Your resume</p>
      <h2>Upload a PDF resume</h2>
      <label className="dropzone">
        <input type="file" accept=".pdf,application/pdf" onChange={(e) => setFile(e.target.files?.[0] || null)} />
        <span className="upload-icon">↑</span>
        <strong>{file ? file.name : "Choose a PDF or drag it here"}</strong>
        <small>PDF only · 5 MB maximum · Stored privately</small>
      </label>
      {error && <div className="error">{error}</div>}
      <div className="button-row">
        <button className="secondary" onClick={onSkip}>Continue without resume</button>
        <button className="primary" disabled={!file || loading} onClick={onUpload}>{loading ? "Processing…" : "Review resume"}</button>
      </div>
    </main>
  );
}
