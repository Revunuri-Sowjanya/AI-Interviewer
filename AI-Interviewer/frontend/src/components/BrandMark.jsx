export default function BrandMark() {
  return (
    <svg viewBox="0 0 48 48" role="img" aria-label="PrepWise logo" focusable="false">
      <defs>
        <linearGradient id="prepwise-mark-gradient" x1="4" y1="3" x2="44" y2="45" gradientUnits="userSpaceOnUse">
          <stop stopColor="#7c3aed" />
          <stop offset="1" stopColor="#155eef" />
        </linearGradient>
      </defs>
      <rect x="2" y="2" width="44" height="44" rx="15" fill="url(#prepwise-mark-gradient)" />
      <path d="M12 13.5a4.5 4.5 0 0 1 4.5-4.5h15a4.5 4.5 0 0 1 4.5 4.5v12a4.5 4.5 0 0 1-4.5 4.5H23l-8 7v-7.4a4.5 4.5 0 0 1-3-4.1z" fill="none" stroke="#fff" strokeWidth="2.1" strokeLinejoin="round"/>
      <path d="m17 23 4-8 4 8m-6.5-3h5M29 17v7" fill="none" stroke="#fff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
      <path d="m36 6 .9 2.5 2.5.9-2.5.9L36 13l-.9-2.7-2.5-.9 2.5-.9z" fill="#fde68a"/>
    </svg>
  );
}
