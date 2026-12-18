import { useEffect, useState } from 'react';
import type { CSSProperties } from 'react';
import { motion } from 'framer-motion';
import confetti from 'canvas-confetti';
import { formatTime } from '../game/scenes';
import { saveScore } from '../game/leaderboard';
import { BrandBar } from '../components/BrandBar';
import { sound } from '../game/sound';
import type { Scene } from '../game/types';

const COLORS = ['#FFC72C', '#DA291C', '#1FA2FF', '#ffffff', '#34A853'];

function fireConfetti() {
  try {
    confetti({ particleCount: 150, spread: 85, origin: { y: 0.35 }, colors: COLORS });
    setTimeout(() => confetti({ particleCount: 80, spread: 110, angle: 60, origin: { x: 0, y: 0.65 }, colors: COLORS }), 200);
    setTimeout(() => confetti({ particleCount: 80, spread: 110, angle: 120, origin: { x: 1, y: 0.65 }, colors: COLORS }), 350);
  } catch { /* ignore */ }
}

export function ResultsScreen({
  scene,
  name,
  timeMs,
  onSaved,
  onPlayAgain,
  onHome,
}: {
  scene: Scene;
  name: string;
  timeMs: number;
  onSaved: () => void;
  onPlayAgain: () => void;
  onHome?: () => void;
}) {
  const [saving, setSaving] = useState(false);
  const hasBoxes = scene.fryBoxes && scene.fryBoxes.length > 0;
  // Use the pre-baked reveal image (circles drawn into the pixels) — no app-side
  // positioning, so the circles are always perfectly on the fries.
  const revealSrc = scene.image.replace('.webp', '-reveal.webp');

  useEffect(() => {
    sound.win();
    fireConfetti();
  }, []);

  const save = async () => {
    setSaving(true);
    try {
      await saveScore({ name, sceneId: scene.id, sceneTitle: scene.title, timeMs, fryCount: scene.fryCount });
    } catch (e) {
      console.error('saveScore failed', e);
    }
    onSaved();
  };

  return (
    <div className="screen warm-bg no-scrollbar" style={{ justifyContent: 'flex-start', overflowY: 'auto', paddingTop: 'clamp(62px, 10vmin, 104px)' }}>
      <BrandBar showTitle={false} onHome={onHome} />
      <motion.div initial={{ scale: 0.6, opacity: 0 }} animate={{ scale: 1, opacity: 1 }} transition={{ type: 'spring', stiffness: 220, damping: 16 }} style={{ textAlign: 'center', zIndex: 2 }}>
        <div style={{ fontFamily: 'var(--font-display)', fontWeight: 600, color: 'var(--charcoal)', fontSize: 'clamp(18px, 3vmin, 30px)' }}>
          Great spying, {name}! 🎉
        </div>
        <div style={{ display: 'flex', alignItems: 'baseline', gap: 12, justifyContent: 'center', marginTop: 4 }}>
          <span style={{ fontFamily: 'var(--font-display)', fontWeight: 700, color: 'var(--mcd-red)', fontSize: 'clamp(18px, 3vmin, 28px)' }}>YOUR TIME</span>
          <span className="title-fryspy" style={{ fontSize: 'clamp(46px, 10vmin, 110px)' }}>{formatTime(timeMs)}</span>
        </div>
      </motion.div>

      <motion.div initial={{ y: 30, opacity: 0 }} animate={{ y: 0, opacity: 1 }} transition={{ delay: 0.15 }} style={revealWrap}>
        <img src={revealSrc} alt={scene.title} style={{ display: 'block', maxWidth: 'min(94vw, 1200px)', maxHeight: '56vh', width: 'auto', height: 'auto' }} />
        <div style={revealCaption}>
          {hasBoxes
            ? `Here's where Deets was hiding in ${scene.title}! 🌿`
            : `All ${scene.fryCount} Deets were hiding in ${scene.title}!`}
        </div>
      </motion.div>

      <div style={{ display: 'flex', gap: 'clamp(10px, 2vmin, 18px)', marginTop: 'clamp(16px, 3vmin, 28px)', flexWrap: 'wrap', justifyContent: 'center', zIndex: 2, paddingBottom: 24 }}>
        <button className="btn btn-green" disabled={saving} onClick={save}>
          {saving ? 'Saving…' : '🏆 Save My Time'}
        </button>
        <button className="btn btn-yellow" disabled={saving} onClick={onPlayAgain}>🔄 Play Again</button>
      </div>
    </div>
  );
}

const revealWrap: CSSProperties = {
  position: 'relative',
  display: 'inline-block',
  flexShrink: 0,
  marginTop: 'clamp(12px, 2.4vmin, 24px)',
  borderRadius: 16,
  overflow: 'hidden',
  boxShadow: 'var(--shadow-soft)',
  border: '4px solid #fff',
  zIndex: 2,
  lineHeight: 0,
};

const revealCaption: CSSProperties = {
  background: 'var(--charcoal)',
  color: '#fff',
  fontFamily: 'var(--font-display)',
  fontWeight: 600,
  fontSize: 'clamp(13px, 2vmin, 20px)',
  padding: '10px 16px',
  textAlign: 'center',
  lineHeight: 1.25,
};
