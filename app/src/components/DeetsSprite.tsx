import type { CSSProperties } from 'react';

/** Deets — the cheerful kid explorer sprite. Uses /deets.png so swapping the
 *  character with a real photo is as simple as replacing the PNG. */
export function DeetsSprite({
  size = 120,
  className = '',
  style,
}: {
  size?: number;
  className?: string;
  style?: CSSProperties;
}) {
  return (
    <img
      src="/deets.png?v=8"
      alt="Deets"
      draggable={false}
      className={className}
      style={{
        height: size,
        width: 'auto',
        display: 'block',
        objectFit: 'contain',
        userSelect: 'none',
        ...style,
      }}
    />
  );
}
