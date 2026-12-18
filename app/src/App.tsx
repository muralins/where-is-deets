import { useEffect, useState } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import { NameScreen } from './screens/NameScreen';
import { IntroScreen } from './screens/IntroScreen';
import { CountdownScreen } from './screens/CountdownScreen';
import { GameScreen } from './screens/GameScreen';
import { ResultsScreen } from './screens/ResultsScreen';
import { LeaderboardScreen } from './screens/LeaderboardScreen';
import { pickRandomScene } from './game/scenes';
import type { Phase, Scene } from './game/types';

const variants = {
  initial: { opacity: 0, scale: 0.96 },
  animate: { opacity: 1, scale: 1 },
  exit: { opacity: 0, scale: 1.03 },
};

export default function App() {
  const [phase, setPhase] = useState<Phase>('name');
  const [name, setName] = useState('');
  const [scene, setScene] = useState<Scene>(() => pickRandomScene());
  const [timeMs, setTimeMs] = useState(0);

  const newScene = () => setScene((prev) => pickRandomScene(prev?.id));
  const playAgain = () => { newScene(); setPhase('countdown'); };
  const goHome = () => setPhase('name');

  // Preload the upcoming scene during the countdown so the game shows instantly
  // (no loading screen between "GO!" and the picture).
  useEffect(() => {
    if (phase === 'countdown' && scene) {
      const img = new Image();
      img.src = scene.image;
    }
  }, [phase, scene]);

  return (
    <div className="stage">
      <AnimatePresence mode="wait">
        <motion.div
          key={phase}
          variants={variants}
          initial="initial"
          animate="animate"
          exit="exit"
          transition={{ duration: 0.45, ease: [0.2, 0.8, 0.2, 1] }}
          style={{ position: 'absolute', inset: 0 }}
        >
          {phase === 'name' && (
            <NameScreen onSubmit={(n) => { setName(n); setPhase('intro'); }} />
          )}
          {phase === 'intro' && (
            <IntroScreen name={name} onPlay={playAgain} onStartOver={() => { setName(''); setPhase('name'); }} onHome={goHome} />
          )}
          {phase === 'countdown' && <CountdownScreen onDone={() => setPhase('playing')} onHome={goHome} />}
          {phase === 'playing' && (
            <GameScreen key={scene.id} scene={scene} onDone={(ms) => { setTimeMs(ms); setPhase('results'); }} onHome={goHome} />
          )}
          {phase === 'results' && (
            <ResultsScreen
              scene={scene}
              name={name}
              timeMs={timeMs}
              onSaved={() => setPhase('leaderboard')}
              onPlayAgain={playAgain}
              onHome={goHome}
            />
          )}
          {phase === 'leaderboard' && (
            <LeaderboardScreen
              scene={scene}
              name={name}
              justTimeMs={timeMs}
              onPlayAgain={playAgain}
              onStartOver={() => { setName(''); setPhase('name'); }}
              onHome={goHome}
            />
          )}
        </motion.div>
      </AnimatePresence>
      <div style={{ position: 'fixed', bottom: 4, right: 7, zIndex: 9999, fontFamily: 'var(--font-body)', fontSize: 10, fontWeight: 800, color: 'rgba(0,0,0,0.4)', pointerEvents: 'none' }}>build 7</div>
    </div>
  );
}
