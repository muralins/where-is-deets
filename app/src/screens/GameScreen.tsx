import { useEffect, useRef, useState } from 'react';
import type { CSSProperties } from 'react';
import { motion } from 'framer-motion';
import { PosseChip } from '../components/Logos';
import { DeetsSprite } from '../components/DeetsSprite';
import { ZoomPanImage } from '../components/ZoomPanImage';
import { useStopwatch } from '../game/useStopwatch';
import { formatTime } from '../game/scenes';
import { sound } from '../game/sound';
import type { Scene } from '../game/types';

const DEFAULT_ASPECT = 2400 / 1340;
const HIT = 0.05; // tap tolerance, as a fraction of image width

export function GameScreen({ scene, onDone, onHome }: { scene: Scene; onDone: (ms: number) => void; onHome?: () => void }) {
  const [loaded, setLoaded] = useState(false);
  const [found, setFound] = useState<{ i: number; x: number; y: number }[]>([]);
  const { elapsedMs, running, start, stop } = useStopwatch();
  const finishing = useRef(false);

  const target = scene.fryBoxes.length;

  const finishGame = (win: boolean) => {
    if (finishing.current || !running) return;
    finishing.current = true;
    const ms = stop();
    if (win) sound.win(); else sound.done();
    onDone(ms);
  };

  useEffect(() => { if (loaded) start(); }, [loaded, start]);

  // tap-to-find
  const onTapImage = (nx: number, ny: number) => {
    if (!running) return;
    let best = -1;
    let bestD = HIT;
    scene.fryBoxes.forEach((b, i) => {
      if (found.some((f) => f.i === i)) return;
      const dx = nx - b.x;
      const dy = (ny - b.y) / DEFAULT_ASPECT;
      const d = Math.hypot(dx, dy);
      if (d < bestD) { bestD = d; best = i; }
    });
    if (best >= 0) {
      setFound((f) => [...f, { i: best, x: nx, y: ny }]); // circle exactly where tapped
      sound.pop();
    }
  };

  // auto-complete when all found
  useEffect(() => {
    if (running && target > 0 && found.length >= target) {
      const t = setTimeout(() => finishGame(true), 800);
      return () => clearTimeout(t);
    }
    return undefined;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [found.length, running, target]);

  // spacebar = give up / done
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.code === 'Space' || e.key === ' ') { e.preventDefault(); finishGame(found.length >= target && target > 0); }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  });

  const markers = found.map((f) => ({ x: f.x, y: f.y }));
  const allFound = target > 0 && found.length >= target;

  return (
    <div className="screen warm-bg" style={{ padding: 0 }}>
      <motion.div
        className="game-frame"
        initial={{ scale: 0.97, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        transition={{ type: 'spring', stiffness: 220, damping: 24 }}
      >
        {/* ---- slim top bar ---- */}
        <div className="frame-bar">
          <PosseChip size="clamp(18px, 2.7vmin, 30px)" onClick={onHome} />
          <div style={{ textAlign: 'center', minWidth: 0, flex: 1, lineHeight: 1.05 }}>
            <span className="title-fryspy" style={{ fontSize: 'clamp(15px, 2.6vmin, 30px)' }}>WHERE IS DEETS?</span>
            <span style={{ fontFamily: 'var(--font-display)', fontWeight: 600, color: 'var(--mcd-red)', fontSize: 'clamp(12px, 1.9vmin, 20px)', marginLeft: 8, whiteSpace: 'nowrap' }}>
              Find {scene.fryCount} Deets! 🔍
            </span>
          </div>
        </div>

        {/* ---- image stage ---- */}
        <div className="frame-stage">
          <ZoomPanImage src={scene.image} resetKey={scene.id} onLoad={() => setLoaded(true)} markers={markers} onTap={onTapImage} />
          {!loaded && (
            <div style={{ position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', background: '#0d2215', zIndex: 6 }}>
              <div className="anim-bob"><DeetsSprite size={92} /></div>
            </div>
          )}
        </div>

        {/* ---- slim bottom bar ---- */}
        <div className="frame-bar">
          <div style={findBadge}>
            <span className="show-mobile-inline" style={{ alignItems: 'center' }}><DeetsSprite size={22} /></span>
            {Array.from({ length: target }).map((_, i) => {
              const got = found.length > i;
              return (
                <motion.div
                  key={i}
                  className="hide-mobile"
                  animate={{ scale: got ? 1 : 0.85, opacity: got ? 1 : 0.28, filter: got ? 'grayscale(0)' : 'grayscale(1)' }}
                  transition={{ type: 'spring', stiffness: 340, damping: 16 }}
                  style={{ display: 'flex' }}
                >
                  <DeetsSprite size={target > 7 ? 20 : 24} />
                </motion.div>
              );
            })}
            <span style={{ fontFamily: 'var(--font-display)', fontWeight: 700, color: allFound ? 'var(--mcd-green)' : 'var(--mcd-red)', fontSize: 'clamp(14px, 2.2vmin, 22px)', marginLeft: 4 }}>
              {found.length}/{scene.fryCount}
            </span>
          </div>

          <motion.button
            className="btn btn-green"
            whileTap={{ scale: 0.96 }}
            onClick={() => finishGame(allFound)}
            style={{ padding: 'clamp(7px, 1.3vmin, 12px) clamp(14px, 3.6vmin, 40px)', fontSize: 'clamp(14px, 2.6vmin, 27px)' }}
          >
            {allFound ? '🎉 All Found!' : '✋ I’m Done!'}
            <span className="hide-mobile" style={{ fontFamily: 'var(--font-body)', fontWeight: 700, fontSize: 'clamp(10px, 1.4vmin, 13px)', opacity: 0.85, marginLeft: 4 }}>· Space</span>
          </motion.button>

          <div style={timerBox}>
            <span style={{ fontSize: 10, opacity: 0.8, letterSpacing: 1.5 }}>⏱</span>
            <span style={{ fontFamily: 'var(--font-display)', fontWeight: 700, fontSize: 'clamp(15px, 2.8vmin, 30px)', fontVariantNumeric: 'tabular-nums' }}>
              {formatTime(elapsedMs)}
            </span>
          </div>
        </div>
      </motion.div>
    </div>
  );
}

const findBadge: CSSProperties = {
  display: 'flex',
  alignItems: 'center',
  gap: 3,
  background: '#fff',
  borderRadius: 14,
  padding: '4px 12px',
  boxShadow: '0 3px 10px rgba(0,0,0,0.14)',
};

const timerBox: CSSProperties = {
  display: 'flex',
  alignItems: 'center',
  gap: 6,
  background: 'var(--charcoal)',
  color: '#fff',
  borderRadius: 14,
  padding: '4px 16px',
  minWidth: 'clamp(90px, 13vmin, 140px)',
  justifyContent: 'flex-end',
  boxShadow: '0 3px 10px rgba(0,0,0,0.2)',
};
