import { DeetsSprite } from './DeetsSprite';

const EMOJI = [
  { e: '🌿', x: 6, y: 16, s: 58, d: 6.5, delay: 0 },
  { e: '🦜', x: 86, y: 12, s: 56, d: 7.5, delay: 0.6 },
  { e: '🦥', x: 12, y: 72, s: 56, d: 6, delay: 1.1 },
  { e: '🌺', x: 90, y: 70, s: 52, d: 8, delay: 0.3 },
  { e: '🌴', x: 78, y: 40, s: 44, d: 5, delay: 0.9 },
  { e: '🦋', x: 20, y: 44, s: 46, d: 7, delay: 1.6 },
  { e: '⭐', x: 44, y: 10, s: 32, d: 5.5, delay: 0.2 },
];

const DEETS = [
  { x: 70, y: 74, s: 104, d: 6.5, delay: 0.4, rot: 10 },
  { x: 28, y: 14, s: 84, d: 7.2, delay: 1.0, rot: -8 },
];

/** Decorative, slowly floating rainforest elements + Deets behind menu content. */
export function FloatingFood() {
  return (
    <div style={{ position: 'absolute', inset: 0, overflow: 'hidden', pointerEvents: 'none', zIndex: 0 }}>
      {EMOJI.map((it, i) => (
        <div
          key={`e${i}`}
          className="anim-float"
          style={{
            position: 'absolute',
            left: `${it.x}%`,
            top: `${it.y}%`,
            fontSize: it.s,
            animationDuration: `${it.d}s`,
            animationDelay: `${it.delay}s`,
            opacity: 0.9,
            filter: 'drop-shadow(0 6px 10px rgba(0,0,0,0.2))',
          }}
        >
          {it.e}
        </div>
      ))}
      {DEETS.map((it, i) => (
        <div
          key={`t${i}`}
          className="anim-float"
          style={{
            position: 'absolute',
            left: `${it.x}%`,
            top: `${it.y}%`,
            ['--rot' as string]: `${it.rot}deg`,
            animationDuration: `${it.d}s`,
            animationDelay: `${it.delay}s`,
            opacity: 0.94,
            filter: 'drop-shadow(0 8px 12px rgba(0,0,0,0.25))',
          }}
        >
          <DeetsSprite size={it.s} />
        </div>
      ))}
    </div>
  );
}
