import { useEffect, useState } from 'react';
import type { CSSProperties } from 'react';
import { motion } from 'framer-motion';
import { BrandBar } from '../components/BrandBar';
import { FloatingFood } from '../components/FloatingFood';
import { sceneLeaderboard, overallLeaderboard } from '../game/leaderboard';
import { formatTime } from '../game/scenes';
import { sound } from '../game/sound';
import type { Scene, ScoreEntry } from '../game/types';

const MEDALS = ['🥇', '🥈', '🥉'];

export function LeaderboardScreen({
  scene,
  name,
  justTimeMs,
  onPlayAgain,
  onStartOver,
  onHome,
}: {
  scene: Scene;
  name: string;
  justTimeMs: number;
  onPlayAgain: () => void;
  onStartOver: () => void;
  onHome?: () => void;
}) {
  const [sceneRows, setSceneRows] = useState<ScoreEntry[] | null>(null);
  const [allRows, setAllRows] = useState<ScoreEntry[] | null>(null);

  useEffect(() => {
    let alive = true;
    (async () => {
      const [s, a] = await Promise.allSettled([sceneLeaderboard(scene.id), overallLeaderboard()]);
      if (!alive) return;
      setSceneRows(s.status === 'fulfilled' ? s.value : []);
      setAllRows(a.status === 'fulfilled' ? a.value : []);
    })();
    return () => { alive = false; };
  }, [scene.id]);

  const isMe = (r: ScoreEntry) => r.name === name && Math.abs(Math.round(r.timeMs) - Math.round(justTimeMs)) < 50;

  return (
    <div className="screen warm-bg no-scrollbar" style={{ justifyContent: 'flex-start', overflowY: 'auto', paddingTop: 'clamp(70px, 12vmin, 116px)' }}>
      <FloatingFood />
      <BrandBar showTitle={false} onHome={onHome} />

      <motion.h1 initial={{ scale: 0.7, opacity: 0 }} animate={{ scale: 1, opacity: 1 }} transition={{ type: 'spring' }} className="title-fryspy" style={{ fontSize: 'clamp(34px, 6vmin, 64px)', zIndex: 2 }}>
        🏆 Leaderboard
      </motion.h1>

      <div style={boardsRow}>
        <Board title={`This World`} subtitle={scene.title} rows={sceneRows} isMe={isMe} showScene={false} />
        <Board title={`All-Time Best`} subtitle="Every world" rows={allRows} isMe={isMe} showScene />
      </div>

      <div style={{ display: 'flex', gap: 'clamp(10px, 2vmin, 18px)', margin: 'clamp(18px, 3vmin, 30px) 0 28px', flexWrap: 'wrap', justifyContent: 'center', zIndex: 2 }}>
        <button className="btn btn-green" onClick={() => { sound.pop(); onPlayAgain(); }}>▶ Next World, {name}!</button>
        <button className="btn btn-ghost" onClick={onStartOver}>↩ New Player</button>
      </div>
    </div>
  );
}

function Board({
  title,
  subtitle,
  rows,
  isMe,
  showScene,
}: {
  title: string;
  subtitle: string;
  rows: ScoreEntry[] | null;
  isMe: (r: ScoreEntry) => boolean;
  showScene: boolean;
}) {
  return (
    <div className="card" style={boardCard}>
      <div style={{ textAlign: 'center', marginBottom: 8 }}>
        <div style={{ fontFamily: 'var(--font-display)', fontWeight: 700, color: 'var(--mcd-red)', fontSize: 'clamp(18px, 2.8vmin, 26px)' }}>{title}</div>
        <div style={{ fontFamily: 'var(--font-body)', fontWeight: 700, color: 'var(--charcoal)', fontSize: 13, opacity: 0.7 }}>{subtitle}</div>
      </div>

      {rows === null && <div style={{ textAlign: 'center', padding: 24 }}><div style={spinner} /></div>}
      {rows !== null && rows.length === 0 && (
        <div style={{ textAlign: 'center', padding: '20px 8px', color: 'var(--charcoal)', fontWeight: 700, opacity: 0.7 }}>
          Be the first on the board! 🌿
        </div>
      )}
      {rows !== null && rows.map((r, i) => (
        <motion.div
          key={r.id ?? i}
          initial={{ x: -20, opacity: 0 }}
          animate={{ x: 0, opacity: 1 }}
          transition={{ delay: i * 0.05 }}
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: 10,
            padding: '8px 10px',
            borderRadius: 12,
            background: isMe(r) ? 'rgba(255,199,44,0.45)' : i % 2 ? 'rgba(0,0,0,0.03)' : 'transparent',
            outline: isMe(r) ? '2px solid var(--mcd-yellow-deep)' : 'none',
          }}
        >
          <span style={{ width: 30, textAlign: 'center', fontSize: 18 }}>{MEDALS[i] ?? <b style={{ color: 'var(--charcoal)' }}>{i + 1}</b>}</span>
          <span style={{ flex: 1, fontFamily: 'var(--font-body)', fontWeight: 800, color: 'var(--ink)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
            {r.name}
            {showScene && <span style={{ fontWeight: 700, opacity: 0.55, fontSize: 12 }}> · {r.sceneTitle}</span>}
          </span>
          <span style={{ fontFamily: 'var(--font-display)', fontWeight: 700, color: 'var(--mcd-red)', fontVariantNumeric: 'tabular-nums' }}>{formatTime(r.timeMs)}</span>
        </motion.div>
      ))}
    </div>
  );
}

const boardsRow: CSSProperties = {
  display: 'flex',
  gap: 'clamp(12px, 2.4vmin, 26px)',
  justifyContent: 'center',
  flexWrap: 'wrap',
  width: 'min(96vw, 980px)',
  zIndex: 2,
  marginTop: 12,
};

const boardCard: CSSProperties = {
  flex: '1 1 360px',
  maxWidth: 460,
  padding: 'clamp(14px, 2.4vmin, 24px)',
};

const spinner: CSSProperties = {
  width: 40,
  height: 40,
  margin: '0 auto',
  borderRadius: '50%',
  border: '5px solid rgba(0,0,0,0.12)',
  borderTopColor: 'var(--mcd-red)',
  animation: 'spin-slow 0.9s linear infinite',
};
