import { motion } from 'framer-motion';
import { PosseChip } from './Logos';

/** Overlay brand chrome for menu-style screens: Palatine Posse (left), TACO-SPY
 *  or event banner (center). The in-game frame draws its own bar instead. */
export function BrandBar({ subtitle, showTitle = true, centerWwc = true, onHome }: { subtitle?: string; showTitle?: boolean; centerWwc?: boolean; bigGoogle?: boolean; onHome?: () => void }) {
  return (
    <motion.header
      initial={{ y: -40, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      transition={{ type: 'spring', stiffness: 260, damping: 22 }}
      style={{
        position: 'absolute', top: 0, left: 0, right: 0,
        display: 'flex', justifyContent: 'space-between', alignItems: 'center',
        padding: 'clamp(8px, 2vmin, 22px)', zIndex: 30, pointerEvents: 'none', gap: 8,
      }}
    >
      <PosseChip onClick={onHome} />
      {showTitle ? (
        <div style={{ textAlign: 'center', flex: 1, minWidth: 0, marginTop: 2 }}>
          <div className="title-fryspy" style={{ fontSize: 'clamp(20px, 4.4vmin, 46px)' }}>WHERE IS DEETS?</div>
          {subtitle && (
            <motion.div
              key={subtitle}
              initial={{ scale: 0.8, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              style={{ fontFamily: 'var(--font-display)', fontWeight: 600, color: '#fff', fontSize: 'clamp(12px, 2.1vmin, 22px)', textShadow: '0 2px 6px rgba(0,0,0,0.5)', marginTop: 2 }}
            >
              {subtitle}
            </motion.div>
          )}
        </div>
      ) : centerWwc ? (
        <div style={{ flex: 1, minWidth: 0, display: 'flex', justifyContent: 'center' }}>
          <div
            style={{
              background: '#132219',
              color: 'var(--mcd-yellow)',
              borderRadius: 12,
              padding: '5px 10px',
              boxShadow: '0 4px 12px rgba(0,0,0,0.3)',
              border: '2px solid var(--mcd-yellow)',
              fontFamily: 'var(--font-display)',
              fontWeight: 700,
              fontSize: 'clamp(11px, 2vmin, 20px)',
              letterSpacing: 0.4,
              textAlign: 'center',
              lineHeight: 1.15,
            }}
          >
            🌴 Arenal · La Fortuna · Monteverde
          </div>
        </div>
      ) : (
        <div style={{ flex: 1 }} />
      )}
    </motion.header>
  );
}
