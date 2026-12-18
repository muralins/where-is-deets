import { useCallback, useLayoutEffect, useRef, useState } from 'react';
import type { CSSProperties, PointerEvent as ReactPointerEvent } from 'react';
import { motion } from 'framer-motion';

type Pt = { x: number; y: number };

const DEFAULT_ASPECT = 2400 / 1340; // all scenes share this ratio

function containSize(W: number, H: number, A: number) {
  return W / H > A ? { w: H * A, h: H } : { w: W, h: W / A };
}

/** Scene viewer with tap-to-find. Tapping reports the tapped point in
 *  image-normalized coords via onTap; `markers` (found fry centers) are drawn
 *  as circles that track zoom/pan. +/- zoom and drag-pan (when zoomed). */
export function ZoomPanImage({
  src,
  onLoad,
  resetKey,
  markers = [],
  onTap,
}: {
  src: string;
  onLoad?: () => void;
  resetKey?: string;
  markers?: Pt[];
  onTap?: (nx: number, ny: number) => void;
}) {
  const wrap = useRef<HTMLDivElement>(null);
  const imgRef = useRef<HTMLImageElement>(null);
  const [size, setSize] = useState<{ w: number; h: number }>({ w: 0, h: 0 });
  const [aspect, setAspect] = useState(DEFAULT_ASPECT);
  const [scale, setScale] = useState(1);
  const [off, setOff] = useState<Pt>({ x: 0, y: 0 });
  const [prevResetKey, setPrevResetKey] = useState(resetKey);
  const [dragging, setDragging] = useState(false);
  const drag = useRef<{ x: number; y: number; ox: number; oy: number; moved: boolean } | null>(null);

  if (prevResetKey !== resetKey) {
    setPrevResetKey(resetKey);
    setScale(1);
    setOff({ x: 0, y: 0 });
  }

  useLayoutEffect(() => {
    const el = wrap.current;
    if (!el) return undefined;
    const measure = () => setSize({ w: el.clientWidth, h: el.clientHeight });
    measure();
    const ro = new ResizeObserver(measure);
    ro.observe(el);
    return () => ro.disconnect();
  }, []);

  const clamp = useCallback((o: Pt, s: number): Pt => {
    const maxX = (size.w * (s - 1)) / 2;
    const maxY = (size.h * (s - 1)) / 2;
    return { x: Math.max(-maxX, Math.min(maxX, o.x)), y: Math.max(-maxY, Math.min(maxY, o.y)) };
  }, [size]);

  const zoomBy = (d: number) => {
    const ns = Math.max(1, Math.min(3, scale + d));
    setScale(ns);
    setOff((o) => clamp(ns === 1 ? { x: 0, y: 0 } : o, ns));
  };

  const onPointerDown = (e: ReactPointerEvent) => {
    (e.target as HTMLElement).setPointerCapture?.(e.pointerId);
    setDragging(true);
    drag.current = { x: e.clientX, y: e.clientY, ox: off.x, oy: off.y, moved: false };
  };
  const onPointerMove = (e: ReactPointerEvent) => {
    if (!drag.current) return;
    const dx = e.clientX - drag.current.x;
    const dy = e.clientY - drag.current.y;
    if (Math.abs(dx) + Math.abs(dy) > 6) drag.current.moved = true;
    if (scale > 1) setOff(clamp({ x: drag.current.ox + dx, y: drag.current.oy + dy }, scale));
  };
  const onPointerUp = (e: ReactPointerEvent) => {
    const d = drag.current;
    drag.current = null;
    setDragging(false);
    if (!d || d.moved || !onTap) return;
    // Use the image's actual on-screen rect — it already reflects every zoom/pan
    // transform, so the tap maps exactly onto the displayed picture.
    const im = imgRef.current;
    if (!im) return;
    const ir = im.getBoundingClientRect();
    if (ir.width <= 0 || ir.height <= 0) return;
    const nx = (e.clientX - ir.left) / ir.width;
    const ny = (e.clientY - ir.top) / ir.height;
    if (nx >= 0 && nx <= 1 && ny >= 0 && ny <= 1) onTap(nx, ny);
  };

  const box = containSize(size.w, size.h, aspect);

  return (
    <div
      ref={wrap}
      style={{
        position: 'absolute', inset: 0, overflow: 'hidden', touchAction: 'none',
        cursor: scale > 1 ? 'grab' : 'pointer',
        background: 'radial-gradient(circle at 50% 40%, #173b26, #09170f)',
      }}
      onPointerDown={onPointerDown}
      onPointerMove={onPointerMove}
      onPointerUp={onPointerUp}
    >
      <div
        style={{
          position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center',
          transform: `translate(${off.x}px, ${off.y}px) scale(${scale})`,
          transition: dragging ? 'none' : 'transform 160ms ease-out',
          willChange: 'transform',
        }}
      >
        <div style={{ position: 'relative', width: box.w || '100%', height: box.h || '100%' }}>
          <img
            ref={imgRef}
            src={src}
            alt=""
            draggable={false}
            onLoad={(e) => {
              const im = e.currentTarget;
              if (im.naturalWidth) setAspect(im.naturalWidth / im.naturalHeight);
              onLoad?.();
            }}
            style={{ width: '100%', height: '100%', objectFit: 'fill', display: 'block', userSelect: 'none' }}
          />
          {markers.map((m, i) => (
            <div
              key={i}
              style={{
                position: 'absolute', left: `${m.x * 100}%`, top: `${m.y * 100}%`,
                width: '7%', aspectRatio: '1 / 1', transform: 'translate(-50%, -50%)',
                pointerEvents: 'none',
              }}
            >
              <motion.div
                initial={{ scale: 0.2, opacity: 0 }}
                animate={{ scale: 1, opacity: 1 }}
                transition={{ type: 'spring', stiffness: 320, damping: 15 }}
                style={{
                  width: '100%', height: '100%', borderRadius: '50%',
                  border: '4px solid #1FA2FF',
                  boxShadow: '0 0 0 3px #fff, 0 0 14px rgba(31,162,255,0.85)',
                }}
              />
            </div>
          ))}
        </div>
      </div>

      <div style={{ position: 'absolute', left: 12, bottom: 12, display: 'flex', gap: 8, zIndex: 5 }}>
        <button type="button" aria-label="Zoom in" style={zoomBtn} onClick={() => zoomBy(0.6)}>＋</button>
        <button type="button" aria-label="Zoom out" style={zoomBtn} onClick={() => zoomBy(-0.6)}>－</button>
      </div>
    </div>
  );
}

const zoomBtn: CSSProperties = {
  width: 50, height: 50, borderRadius: 14, border: 'none',
  background: 'rgba(20,20,22,0.78)', color: '#fff', fontSize: 26, fontWeight: 700,
  cursor: 'pointer', boxShadow: '0 4px 12px rgba(0,0,0,0.3)', lineHeight: 1,
};
