export function ColorfulEventAIIcon({ size = 32 }: { size?: number }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 32 32"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
    >
      <defs>
        <linearGradient id="aiGradient" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stopColor="#a855f7" />
          <stop offset="50%" stopColor="#6d28d9" />
          <stop offset="100%" stopColor="#4c1d95" />
        </linearGradient>
      </defs>
      {/* Magic wand star */}
      <path
        d="M16 2L18 10L26 12L18 14L16 22L14 14L6 12L14 10L16 2Z"
        fill="url(#aiGradient)"
      />
      {/* Sparkles */}
      <circle cx="8" cy="6" r="1.5" fill="#a855f7" />
      <circle cx="24" cy="8" r="1.5" fill="#a855f7" />
      <circle cx="26" cy="24" r="1.5" fill="#6d28d9" />
      <circle cx="6" cy="26" r="1.5" fill="#6d28d9" />
      {/* Small stars */}
      <path d="M22 22L22.5 24L24.5 24.5L22.5 25L22 27L21.5 25L19.5 24.5L21.5 24L22 22Z" fill="#a855f7" />
      <path d="M10 24L10.5 25.5L12 26L10.5 26.5L10 28L9.5 26.5L8 26L9.5 25.5L10 24Z" fill="#4c1d95" />
    </svg>
  );
}
