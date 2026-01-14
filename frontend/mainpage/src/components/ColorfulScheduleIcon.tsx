export function ColorfulScheduleIcon({ size = 32 }: { size?: number }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 32 32"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
    >
      <defs>
        <linearGradient id="scheduleGradient" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stopColor="#0891b2" />
          <stop offset="50%" stopColor="#0e7490" />
          <stop offset="100%" stopColor="#155e75" />
        </linearGradient>
      </defs>
      {/* Calendar base */}
      <rect x="5" y="7" width="22" height="20" rx="2" fill="url(#scheduleGradient)" />
      {/* Top bar */}
      <rect x="5" y="7" width="22" height="5" rx="2" fill="#0891b2" />
      {/* Binding rings */}
      <circle cx="10" cy="5" r="1.5" fill="#0e7490" />
      <circle cx="16" cy="5" r="1.5" fill="#0e7490" />
      <circle cx="22" cy="5" r="1.5" fill="#0e7490" />
      {/* Date dots */}
      <circle cx="9" cy="16" r="1.2" fill="white" opacity="0.9" />
      <circle cx="13" cy="16" r="1.2" fill="white" opacity="0.9" />
      <circle cx="17" cy="16" r="1.2" fill="white" opacity="0.9" />
      <circle cx="21" cy="16" r="1.2" fill="white" opacity="0.9" />
      <circle cx="9" cy="20" r="1.2" fill="white" opacity="0.9" />
      <circle cx="13" cy="20" r="1.2" fill="white" opacity="0.9" />
      <circle cx="17" cy="20" r="1.2" fill="white" opacity="0.9" />
      <circle cx="21" cy="20" r="1.2" fill="white" opacity="0.9" />
      <circle cx="9" cy="24" r="1.2" fill="white" opacity="0.9" />
      <circle cx="13" cy="24" r="1.2" fill="white" opacity="0.9" />
      <circle cx="17" cy="24" r="1.2" fill="white" opacity="0.9" />
    </svg>
  );
}
