import { useEffect, useState } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import { DeetsSprite } from '../components/DeetsSprite';
import { BrandBar } from '../components/BrandBar';
import { sound } from '../game/sound';

const SEQ = [5, 4, 3, 2, 1];

export function CountdownScreen({ onDone, onHome }: { onDone: () => void; onHome?: () => void }) {
  const [i, setI] = useState(0);
  const [go, setGo] = useState(false);

  useEffect(() => {
    sound.unlock();
    sound.tick();
    let idx = 0;
    const id = setInterval(() => {
      idx += 1;
      if (idx < SEQ.length) {
        setI(idx);
        sound.tick();
      } else if (idx === SEQ.length) {
        setGo(true);
        sound.go();
      } else {
        clearInterval(id);
        onDone();
      }
    }, 850);
    return () => clearInterval(id);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const label = go ? 'GO!' : String(SEQ[i]);

  return (
    <div
      className="screen"
      style={{ background: 'radial-gradient(circle at 50% 35%, #27a35e 0%, #1b7a43 55%, #0d3d22 100%)' }}
    >
      <BrandBar showTitle={false} onHome={onHome} />
      <motion.div
        className="anim-bob"
        style={{ position: 'absolute', bottom: '12%', filter: 'drop-shadow(0 12px 18px rgba(0,0,0,0.3))' }}
      >
        <DeetsSprite size={160} />
      </motion.div>

      <AnimatePresence mode="popLayout">
        <motion.div
          key={label}
          initial={{ scale: 0.2, rotate: -18, opacity: 0 }}
          animate={{ scale: 1, rotate: 0, opacity: 1 }}
          exit={{ scale: 2.4, opacity: 0 }}
          transition={{ type: 'spring', stiffness: 240, damping: 16 }}
          style={{
            fontFamily: 'var(--font-display)',
            fontWeight: 700,
            color: '#fff',
            fontSize: go ? 'clamp(90px, 24vmin, 300px)' : 'clamp(120px, 34vmin, 420px)',
            textShadow: '0 8px 0 rgba(0,0,0,0.25), 0 0 60px rgba(255,210,63,0.5)',
            lineHeight: 1,
          }}
        >
          {label}
        </motion.div>
      </AnimatePresence>

      <motion.p
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        style={{ position: 'absolute', top: '14%', fontFamily: 'var(--font-display)', fontWeight: 600, color: 'rgba(255,255,255,0.95)', fontSize: 'clamp(18px, 3vmin, 30px)' }}
      >
        Get ready to find Deets in the forest…
      </motion.p>
    </div>
  );
}
