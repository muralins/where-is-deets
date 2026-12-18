import { useEffect, useState } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import { SCENES } from '../game/scenes';

const PICKS = [
  'arenal-volcano-lava-trail',
  'la-fortuna-waterfall-basin',
  'monteverde-cloud-forest-reserve',
  'arenal-hanging-bridges',
  'la-fortuna-sloth-sanctuary',
  'monteverde-sky-walk-bridges',
  'la-fortuna-emerald-pool',
  'monteverde-strangler-fig-hollow',
];

/** Auto-crossfading preview of the Costa Rica forests, for the home page. */
export function SceneSlideshow() {
  const imgs = PICKS.map((id) => SCENES.find((s) => s.id === id)?.image).filter(Boolean) as string[];
  const [i, setI] = useState(0);
  useEffect(() => {
    const t = setInterval(() => setI((p) => (p + 1) % imgs.length), 15000);
    return () => clearInterval(t);
  }, [imgs.length]);

  return (
    <div style={{ position: 'relative', width: '100%', aspectRatio: '2400 / 1000', borderRadius: 20, overflow: 'hidden', boxShadow: '0 10px 26px rgba(0,0,0,0.25)', border: '5px solid #fff' }}>
      <AnimatePresence>
        <motion.img
          key={i}
          src={imgs[i]}
          initial={{ opacity: 0, scale: 1.08 }}
          animate={{ opacity: 1, scale: 1 }}
          exit={{ opacity: 0 }}
          transition={{ duration: 0.9 }}
          style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover' }}
        />
      </AnimatePresence>
      <div style={{ position: 'absolute', left: 0, right: 0, bottom: 0, background: 'linear-gradient(transparent, rgba(0,0,0,0.62))', padding: '26px 14px 10px', textAlign: 'center' }}>
        <span style={{ fontFamily: 'var(--font-display)', fontWeight: 600, color: '#fff', fontSize: 'clamp(13px, 2vmin, 20px)', textShadow: '0 2px 6px rgba(0,0,0,0.6)' }}>
          🌿 22 Costa Rica forests to explore — can you find Deets? 🌿
        </span>
      </div>
    </div>
  );
}
