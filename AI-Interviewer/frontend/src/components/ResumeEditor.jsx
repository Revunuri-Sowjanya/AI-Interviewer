export default function ResumeEditor({ profile, setProfile }) {
  const fields = ["skills", "education", "projects", "experience", "internships", "certifications"];
  const update = (field, value) => setProfile({ ...profile, [field]: value.split("\n").filter(Boolean) });
  return (
    <div className="resume-grid">
      {fields.map((field) => (
        <label key={field}>
          <span>{field[0].toUpperCase() + field.slice(1)}</span>
          <textarea value={(profile[field] || []).join("\n")} onChange={(event) => update(field, event.target.value)} />
        </label>
      ))}
    </div>
  );
}
