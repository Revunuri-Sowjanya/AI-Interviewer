export default function PriyaAvatar({ className = "" }) {
  return (
    <span className={`priya-avatar ${className}`} role="img" aria-label="Priya, female AI interview coach">
      <svg viewBox="0 0 64 64" focusable="false">
        <defs>
          <linearGradient id="priya-avatar-bg" x1="5" y1="2" x2="59" y2="62" gradientUnits="userSpaceOnUse">
            <stop stopColor="#f7e9ff" />
            <stop offset="1" stopColor="#dce9ff" />
          </linearGradient>
          <linearGradient id="priya-avatar-hair" x1="12" y1="7" x2="52" y2="59" gradientUnits="userSpaceOnUse">
            <stop stopColor="#49304b" />
            <stop offset="1" stopColor="#211b35" />
          </linearGradient>
          <linearGradient id="priya-avatar-blazer" x1="16" y1="43" x2="48" y2="65" gradientUnits="userSpaceOnUse">
            <stop stopColor="#8b5cf6" />
            <stop offset="1" stopColor="#4338a8" />
          </linearGradient>
        </defs>
        <circle cx="32" cy="32" r="32" fill="url(#priya-avatar-bg)" />
        <path d="M8 64c1.5-12.2 9.4-18.4 24-18.4S54.5 51.8 56 64" fill="url(#priya-avatar-blazer)" />
        <path d="m23 48 9 8 9-8 5 16H18z" fill="#fff" />
        <path d="M25 39h14v12l-7 6-7-6z" fill="#c98268" />
        <path d="M12 30C10 14 19 5 32 5s22 9 20 25l-2 17c-.4 4-3.1 7-7 7h-2V30H23v24h-2c-3.9 0-6.6-3-7-7z" fill="url(#priya-avatar-hair)" />
        <path d="M19 26c0-10 5-15 13-15s13 5 13 15v9c0 10-5.4 16-13 16s-13-6-13-16z" fill="#e7b294" />
        <path d="M17 27c.2-13 6.3-20 15.4-20 8.6 0 14.2 5.5 15 15.1-5.5-.2-10.1-2.8-13.1-7.1-3.5 5.9-9.1 9.5-17.3 10.3z" fill="url(#priya-avatar-hair)" />
        <path d="M18.5 28c-3.3 4.2-3 11.4.3 15.7l2.4-1.2V27.8zM45.5 28c3.3 4.2 3 11.4-.3 15.7l-2.4-1.2V27.8z" fill="#30213b" />
        <path d="M23 29.5c1.4-1 3.1-1.1 4.7-.4m8.6 0c1.6-.7 3.3-.6 4.7.4" fill="none" stroke="#593b38" strokeWidth="1.5" strokeLinecap="round"/>
        <ellipse cx="25.5" cy="33" rx="1.4" ry="1.7" fill="#30213b"/><ellipse cx="38.5" cy="33" rx="1.4" ry="1.7" fill="#30213b"/>
        <path d="m32 34.5-.8 3.4c.5.5 1.1.6 1.7.4m-4.2 3c2 1.7 4.6 1.7 6.6 0" fill="none" stroke="#a85f5b" strokeWidth="1.35" strokeLinecap="round"/>
        <circle cx="18.5" cy="39" r="2.2" fill="#f6d88a"/><circle cx="45.5" cy="39" r="2.2" fill="#f6d88a"/>
        <path d="m23 48 9 8 9-8" fill="none" stroke="#e7e2ff" strokeWidth="1.5"/>
      </svg>
    </span>
  );
}
