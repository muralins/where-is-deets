import type { CSSProperties } from 'react';
import { motion } from 'framer-motion';
import { FloatingFood } from '../components/FloatingFood';
import { BrandBar } from '../components/BrandBar';
import { PoweredBy } from '../components/PoweredBy';
import { sound } from '../game/sound';

export function IntroScreen({
  name,
  onPlay,
  onStartOver,
  onHome,
}: {
  name: string;
  onPlay: () => void;
  onStartOver: () => void;
  onHome?: () => void;
}) {
  return (
    <div className="screen warm-bg no-scrollbar" style={{ justifyContent: 'flex-start', overflowY: 'auto' }}>
      <FloatingFood />
      <BrandBar showTitle={false} centerWwc={false} onHome={onHome} />

      <div style={{ zIndex: 2, width: 'min(980px, 94vw)', textAlign: 'center', marginTop: 'clamp(64px, 11vmin, 116px)', paddingBottom: 24 }}>
        <motion.div
          initial={{ y: -30, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          transition={{ delay: 0.1, type: 'spring', stiffness: 200 }}
          style={{
            background: '#1c1814',
            color: 'var(--mcd-yellow)',
            borderRadius: 18,
            padding: '10px 24px',
            display: 'inline-block',
            boxShadow: 'var(--shadow-soft)',
            border: '3px solid var(--mcd-yellow)',
            fontFamily: 'var(--font-display)',
            fontWeight: 700,
            fontSize: 'clamp(18px, 3.2vmin, 34px)',
            letterSpacing: 1,
          }}
        >
          🌴 Costa Rica Rainforest Hunt
        </motion.div>

        <motion.div initial={{ scale: 0 }} animate={{ scale: 1 }} transition={{ type: 'spring', delay: 0.28, stiffness: 240 }} style={{ marginTop: 16 }}>
          <span style={familyBadge}>★ ARENAL · LA FORTUNA · MONTEVERDE ★</span>
        </motion.div>

        <motion.h1
          className="title-fryspy"
          initial={{ scale: 0.5, opacity: 0 }}
          animate={{ scale: 1, opacity: 1 }}
          transition={{ type: 'spring', delay: 0.36, stiffness: 200 }}
          style={{ fontSize: 'clamp(50px, 12vmin, 136px)', marginTop: 6 }}
        >
          WHERE IS DEETS?
        </motion.h1>

        <motion.p
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.6 }}
          style={{ fontFamily: 'var(--font-display)', fontWeight: 600, color: 'var(--mcd-red)', fontSize: 'clamp(17px, 2.9vmin, 30px)' }}
        >
          Can you spot Deets hiding in the Costa Rica forests? 🌿🔍
        </motion.p>

        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.75 }} style={howRow}>
          <Step n="1" t="Spot Deets" e="🔍" />
          <Step n="2" t="Beat the clock" e="⏱️" />
          <Step n="3" t="Top the board" e="🏆" />
        </motion.div>

        <motion.div initial={{ scale: 0.8, opacity: 0 }} animate={{ scale: 1, opacity: 1 }} transition={{ delay: 0.9, type: 'spring', stiffness: 220 }} style={{ marginTop: 26 }}>
          <button
            className="btn btn-green anim-pulse"
            style={{ fontSize: 'clamp(22px, 3.6vmin, 38px)' }}
            onClick={() => { sound.unlock(); sound.pop(); onPlay(); }}
          >
            ▶&nbsp; Let&apos;s Play, {name}!
          </button>
        </motion.div>

        <button onClick={onStartOver} style={linkBtn}>not {name}? change name</button>
        <PoweredBy style={{ marginTop: 18 }} />
      </div>
    </div>
  );
}

function Step({ n, t, e }: { n: string; t: string; e: string }) {
  return (
    <div style={stepCard}>
      <div style={{ fontSize: 34 }}>{e}</div>
      <div style={{ fontFamily: 'var(--font-display)', fontWeight: 700, color: 'var(--mcd-red)', fontSize: 22 }}>{n}</div>
      <div style={{ fontFamily: 'var(--font-body)', fontWeight: 800, color: 'var(--charcoal)', fontSize: 'clamp(13px, 1.9vmin, 17px)' }}>{t}</div>
    </div>
  );
}

const familyBadge: CSSProperties = {
  display: 'inline-block',
  background: 'var(--mcd-red)',
  color: 'var(--mcd-yellow)',
  fontFamily: 'var(--font-display)',
  fontWeight: 700,
  fontSize: 'clamp(16px, 2.6vmin, 26px)',
  padding: '6px 22px',
  borderRadius: 'var(--radius-pill)',
  letterSpacing: 2,
  boxShadow: '0 6px 0 var(--mcd-red-deep)',
};

const howRow: CSSProperties = {
  display: 'flex',
  gap: 'clamp(10px, 2vmin, 22px)',
  justifyContent: 'center',
  marginTop: 24,
  flexWrap: 'wrap',
};

const stepCard: CSSProperties = {
  background: 'rgba(255,255,255,0.95)',
  borderRadius: 18,
  padding: '12px 20px',
  minWidth: 130,
  display: 'flex',
  flexDirection: 'column',
  alignItems: 'center',
  gap: 2,
  boxShadow: '0 8px 0 rgba(0,0,0,0.12)',
};

const linkBtn: CSSProperties = {
  display: 'block',
  margin: '18px auto 0',
  background: 'transparent',
  border: 'none',
  color: 'var(--charcoal)',
  fontFamily: 'var(--font-body)',
  fontWeight: 700,
  fontSize: 15,
  textDecoration: 'underline',
  cursor: 'pointer',
};
