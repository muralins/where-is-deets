import { useState } from 'react';
import type { CSSProperties } from 'react';
import { motion } from 'framer-motion';
import { FloatingFood } from '../components/FloatingFood';
import { DeetsSprite } from '../components/DeetsSprite';
import { BrandBar } from '../components/BrandBar';
import { SceneSlideshow } from '../components/SceneSlideshow';
import { PoweredBy } from '../components/PoweredBy';
import { randomTacoName } from '../game/nameGen';
import { sound } from '../game/sound';

export function NameScreen({ onSubmit }: { onSubmit: (name: string) => void }) {
  const [name, setName] = useState('');
  const go = () => {
    const n = name.trim();
    if (!n) return;
    sound.unlock();
    sound.pop();
    onSubmit(n);
  };

  return (
    <div className="screen warm-bg no-scrollbar" style={{ justifyContent: 'flex-start', overflowY: 'auto', paddingTop: 'clamp(64px, 11vmin, 106px)' }}>
      <FloatingFood />
      <BrandBar showTitle={false} centerWwc bigGoogle />

      <motion.div
        className="card"
        initial={{ scale: 0.8, opacity: 0, y: 30 }}
        animate={{ scale: 1, opacity: 1, y: 0 }}
        transition={{ type: 'spring', stiffness: 200, damping: 18 }}
        style={{ zIndex: 2, padding: 'clamp(16px, 2.6vmin, 28px)', width: 'min(760px, 94vw)', textAlign: 'center' }}
      >
        <SceneSlideshow />

        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 10, marginTop: 14 }}>
          <div className="anim-bob"><DeetsSprite size={64} /></div>
          <div>
            <h1 style={{ fontSize: 'clamp(24px, 4.2vmin, 44px)', color: 'var(--mcd-red)', lineHeight: 1 }}>Where is Deets?</h1>
            <div style={{ fontFamily: 'var(--font-display)', fontWeight: 600, color: 'var(--mcd-red)', fontSize: 'clamp(13px, 2vmin, 20px)', marginTop: 5, letterSpacing: 1 }}>★ Costa Rica Rainforest Hunt ★</div>
          </div>
        </div>
        <p style={{ fontFamily: 'var(--font-body)', fontWeight: 700, fontSize: 'clamp(13px, 2vmin, 19px)', color: 'var(--charcoal)', marginTop: 8 }}>
          Enter your explorer name to play — like <em>Arenal&nbsp;Scout</em> or <em>Turbo&nbsp;Toucan</em>!
        </p>

        <input
          value={name}
          autoFocus
          maxLength={24}
          onChange={(e) => setName(e.target.value)}
          onKeyDown={(e) => { if (e.key === 'Enter') go(); }}
          placeholder="Type your name…"
          style={inputStyle}
        />
        <div style={{ display: 'flex', gap: 10, justifyContent: 'center', marginTop: 16, flexWrap: 'wrap' }}>
          <button className="btn btn-yellow" onClick={() => { sound.unlock(); sound.pop(); setName(randomTacoName()); }}>🎲 Surprise Me!</button>
          <button className="btn btn-red" disabled={!name.trim()} onClick={go}>Let&apos;s Go! 🌿</button>
        </div>
      </motion.div>

      <PoweredBy style={{ zIndex: 2, margin: '14px 0 24px' }} />
    </div>
  );
}

const inputStyle: CSSProperties = {
  marginTop: 16,
  width: '100%',
  textAlign: 'center',
  fontFamily: 'var(--font-display)',
  fontWeight: 600,
  fontSize: 'clamp(20px, 3vmin, 30px)',
  padding: '14px 20px',
  borderRadius: 18,
  border: '3px solid var(--mcd-yellow)',
  outline: 'none',
  color: 'var(--ink)',
  background: '#fffdf7',
};
