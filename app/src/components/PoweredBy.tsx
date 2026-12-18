import type { CSSProperties } from 'react';

/** "Powered by Google Gemini & Nano Banana 2" credit line. */
export function PoweredBy({ style }: { style?: CSSProperties }) {
  return (
    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 12, flexWrap: 'wrap', ...style }}>
      <img src="/brand/gemini-spark.svg" alt="" style={{ height: 'clamp(26px, 4vmin, 46px)' }} />
      <span style={{ fontFamily: 'var(--font-body)', fontWeight: 800, fontSize: 'clamp(16px, 2.8vmin, 30px)', color: 'var(--charcoal)' }}>
        Powered by Google&nbsp;Gemini &amp; Nano&nbsp;Banana&nbsp;2 image generation
      </span>
    </div>
  );
}
