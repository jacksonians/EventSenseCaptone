export function ColorfulVendorIcon({ size = 32 }: { size?: number }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 32 32"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
    >
      <defs>
        <linearGradient id="vendorGradient" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stopColor="#f97316" />
          <stop offset="50%" stopColor="#ea580c" />
          <stop offset="100%" stopColor="#c2410c" />
        </linearGradient>
      </defs>
      {/* Storefront awning */}
      <path
        d="M4 10L6 6H26L28 10V14H4V10Z"
        fill="url(#vendorGradient)"
      />
      {/* Awning stripes */}
      <rect x="8" y="6" width="2" height="8" fill="#ea580c" opacity="0.5" />
      <rect x="14" y="6" width="2" height="8" fill="#ea580c" opacity="0.5" />
      <rect x="20" y="6" width="2" height="8" fill="#ea580c" opacity="0.5" />
      {/* Store building */}
      <rect x="6" y="14" width="20" height="14" rx="1" fill="#fb923c" />
      {/* Door */}
      <rect x="13" y="18" width="6" height="10" rx="1" fill="#c2410c" />
      {/* Door handle */}
      <circle cx="17" cy="23" r="0.8" fill="#f97316" />
      {/* Windows */}
      <rect x="8" y="17" width="3" height="3" rx="0.5" fill="#fff" opacity="0.9" />
      <rect x="21" y="17" width="3" height="3" rx="0.5" fill="#fff" opacity="0.9" />
      {/* Window panes */}
      <line x1="9.5" y1="17" x2="9.5" y2="20" stroke="#f97316" strokeWidth="0.5" />
      <line x1="8" y1="18.5" x2="11" y2="18.5" stroke="#f97316" strokeWidth="0.5" />
      <line x1="22.5" y1="17" x2="22.5" y2="20" stroke="#f97316" strokeWidth="0.5" />
      <line x1="21" y1="18.5" x2="24" y2="18.5" stroke="#f97316" strokeWidth="0.5" />
    </svg>
  );
}
