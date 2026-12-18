import type { CSSProperties } from 'react';
import type { TacoColor } from '../game/types';

const PALETTES: Record<TacoColor, {
  top: string;
  bottom: string;
  rim: string;
  rimStroke: string;
  stroke: string;
  speckle: string;
  smile: string;
}> = {
  gold: {
    top: '#FFD23F',
    bottom: '#F2A100',
    rim: '#E09812',
    rimStroke: '#A86608',
    stroke: '#B7760A',
    speckle: '#CC860E',
    smile: '#8A5A00',
  },
  blue: {
    top: '#60A5FA',
    bottom: '#2563EB',
    rim: '#1D4ED8',
    rimStroke: '#172554',
    stroke: '#1E3A8A',
    speckle: '#1D4ED8',
    smile: '#172554',
  },
  red: {
    top: '#FB7185',
    bottom: '#E11D48',
    rim: '#BE123C',
    rimStroke: '#6E0E2C',
    stroke: '#881337',
    speckle: '#BE123C',
    smile: '#6E0E2C',
  },
  green: {
    top: '#4ADE80',
    bottom: '#16A34A',
    rim: '#15803D',
    rimStroke: '#104123',
    stroke: '#14532D',
    speckle: '#15803D',
    smile: '#14532D',
  },
  purple: {
    top: '#C084FC',
    bottom: '#9333EA',
    rim: '#7E22CE',
    rimStroke: '#45146B',
    stroke: '#581C87',
    speckle: '#7E22CE',
    smile: '#45146B',
  },
  pink: {
    top: '#F472B6',
    bottom: '#DB2777',
    rim: '#BE185D',
    rimStroke: '#691235',
    stroke: '#831843',
    speckle: '#BE185D',
    smile: '#691235',
  },
};

/** The Magic Taco — a cartoon crunchy taco in blue sunglasses. Pure SVG so it is
 *  always crisp and available (used for UI, loaders, decor, countdown). */
export function TacoSprite({
  size = 120,
  color = 'gold',
  className = '',
  style,
}: {
  size?: number;
  color?: TacoColor;
  className?: string;
  style?: CSSProperties;
}) {
  const pal = PALETTES[color] ?? PALETTES.gold;
  const gradId = `tacoShell-${color}`;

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
        <linearGradient id={gradId} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor={pal.top} />
          <stop offset="1" stopColor={pal.bottom} />
        </linearGradient>
      </defs>
      {/* little gloved hands */}
      <circle cx="14" cy="76" r="6.5" fill="#fff" stroke={pal.stroke} strokeWidth="2.5" />
      <circle cx="106" cy="70" r="6.5" fill="#fff" stroke={pal.stroke} strokeWidth="2.5" />
      {/* back shell rim */}
      <path d="M22 76 A38 38 0 0 1 98 76 Z" fill={pal.rim} stroke={pal.rimStroke} strokeWidth="2.5" />
      {/* lettuce */}
      <circle cx="34" cy="54" r="9.5" fill="#4CBB44" stroke="#2D8228" strokeWidth="2" />
      <circle cx="48" cy="46" r="10.5" fill="#4CBB44" stroke="#2D8228" strokeWidth="2" />
      <circle cx="62" cy="43" r="11" fill="#4CBB44" stroke="#2D8228" strokeWidth="2" />
      <circle cx="76" cy="46" r="10.5" fill="#4CBB44" stroke="#2D8228" strokeWidth="2" />
      <circle cx="88" cy="54" r="9" fill="#4CBB44" stroke="#2D8228" strokeWidth="2" />
      {/* tomato / salsa chunks */}
      <circle cx="42" cy="50" r="4.8" fill="#E8362A" stroke="#A81C14" strokeWidth="1.3" />
      <circle cx="66" cy="46" r="5" fill="#E8362A" stroke="#A81C14" strokeWidth="1.3" />
      <circle cx="81" cy="51" r="4.5" fill="#E8362A" stroke="#A81C14" strokeWidth="1.3" />
      {/* cheese shreds */}
      <polygon points="48,53 56,48 58,51 50,56" fill="#FFE048" />
      <polygon points="71,50 79,46 81,49 73,53" fill="#FFE048" />
      {/* front crunchy taco shell */}
      <path
        d="M19 84 A41 41 0 0 1 101 84 Q101 88 96 88 L24 88 Q19 88 19 84 Z"
        fill={`url(#${gradId})`}
        stroke={pal.stroke}
        strokeWidth="3"
        strokeLinejoin="round"
      />
      {/* shell speckles */}
      <circle cx="32" cy="76" r="1.8" fill={pal.speckle} opacity="0.7" />
      <circle cx="41" cy="65" r="1.5" fill={pal.speckle} opacity="0.7" />
      <circle cx="80" cy="66" r="1.5" fill={pal.speckle} opacity="0.7" />
      <circle cx="88" cy="77" r="1.8" fill={pal.speckle} opacity="0.7" />
      {/* blue sunglasses with white outline */}
      <g>
        <rect x="38.5" y="55.5" width="19" height="16" rx="5.5" fill="#fff" />
        <rect x="62.5" y="55.5" width="19" height="16" rx="5.5" fill="#fff" />
        <rect x="40" y="57" width="16" height="13" rx="4.5" fill="#0A7BD4" />
        <rect x="64" y="57" width="16" height="13" rx="4.5" fill="#0A7BD4" />
        <rect x="55" y="61" width="10" height="3.8" rx="1.5" fill="#0A7BD4" />
        <rect x="42" y="59" width="12" height="4" rx="2" fill="#7DD3FF" opacity="0.85" />
        <rect x="66" y="59" width="12" height="4" rx="2" fill="#7DD3FF" opacity="0.85" />
      </g>
      {/* smile */}
      <path d="M51 74 Q60 83 69 74" fill="none" stroke={pal.smile} strokeWidth="3.4" strokeLinecap="round" />
    </svg>
  );
}
