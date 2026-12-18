import { DeetsSprite } from './DeetsSprite';

/** Brand chips reused across every screen + the game frame. */

export function PosseChip({ size = 'clamp(28px, 4.4vmin, 48px)', onClick }: { size?: string; onClick?: () => void }) {
  return (
    <div
      className="chip-light"
      onClick={onClick}
      role={onClick ? 'button' : undefined}
      aria-label={onClick ? 'Home — start over' : undefined}
      title={onClick ? 'Home' : undefined}
      style={{
        display: 'flex',
        alignItems: 'center',
        gap: 6,
        ...(onClick ? { cursor: 'pointer', pointerEvents: 'auto' as const } : {}),
      }}
    >
      <DeetsSprite size={28} style={{ height: size, width: 'auto', display: 'block' }} />
      <span
        className="hide-mobile"
        style={{
          fontFamily: 'var(--font-display)',
          fontWeight: 700,
          color: 'var(--mcd-red)',
          fontSize: 'clamp(12px, 1.8vmin, 18px)',
          letterSpacing: 0.4,
          whiteSpace: 'nowrap',
        }}
      >
        Where is Deets?
      </span>
    </div>
  );
}

export function GoogleChip({ big = false, size }: { big?: boolean; size?: string }) {
  const h = size ?? (big ? 'clamp(30px, 5vmin, 56px)' : 'clamp(22px, 3.6vmin, 40px)');
  return (
    <div className="chip-light">
      <img src="/brand/google-wordmark.svg" alt="Google" style={{ height: h, display: 'block' }} />
    </div>
  );
}
