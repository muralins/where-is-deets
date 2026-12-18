import type { CSSProperties } from 'react';

/** The Magic Fry — a cartoon fry in blue sunglasses. Pure SVG so it is always
 *  crisp and available (used for UI, loaders, decor, countdown). */
export function FrySprite({
  size = 120,
  className = '',
  style,
}: {
  size?: number;
  className?: string;
  style?: CSSProperties;
}) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 120 120"
      className={className}
      style={style}
      aria-hidden
    >
      <defs>
        <linearGradient id="fryBody" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#FFD23F" />
          <stop offset="1" stopColor="#F2A100" />
        </linearGradient>
      </defs>
      {/* little gloved hands */}
      <circle cx="33" cy="78" r="7" fill="#fff" stroke="#C9820A" strokeWidth="2.5" />
      <circle cx="87" cy="66" r="7" fill="#fff" stroke="#C9820A" strokeWidth="2.5" />
      {/* fry body */}
      <rect x="40" y="18" width="40" height="90" rx="15" fill="url(#fryBody)" stroke="#C9820A" strokeWidth="3" />
      {/* crinkle lines */}
      <g stroke="#E69500" strokeWidth="3" strokeLinecap="round" opacity="0.55">
        <line x1="50" y1="40" x2="50" y2="100" />
        <line x1="60" y1="36" x2="60" y2="102" />
        <line x1="70" y1="40" x2="70" y2="100" />
      </g>
      {/* sunglasses */}
      <g>
        <rect x="43" y="49" width="15" height="12" rx="4.5" fill="#0A7BD4" />
        <rect x="62" y="49" width="15" height="12" rx="4.5" fill="#0A7BD4" />
        <rect x="57" y="52" width="6" height="3.4" rx="1.5" fill="#0A7BD4" />
        <rect x="44.5" y="50.5" width="12" height="4" rx="2" fill="#7DD3FF" opacity="0.85" />
        <rect x="63.5" y="50.5" width="12" height="4" rx="2" fill="#7DD3FF" opacity="0.85" />
      </g>
      {/* smile */}
      <path d="M51 73 Q60 84 69 73" fill="none" stroke="#8a5a00" strokeWidth="3.6" strokeLinecap="round" />
    </svg>
  );
}
