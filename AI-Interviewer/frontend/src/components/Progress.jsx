export default function Progress({ step, total = 5 }) {
  return (
    <div className="progress" aria-label={`Step ${step} of ${total}`}>
      {Array.from({ length: total }).map((_, index) => (
        <span key={index} className={index < step ? "active" : ""} />
      ))}
    </div>
  );
}
