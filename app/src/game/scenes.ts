import scenesData from '../data/scenes.json';
import type { Scene } from './types';

// Bump ASSET_V whenever scene art changes — busts browser/CDN image cache so
// players always get the latest pictures (same filenames would otherwise stick).
const ASSET_V = '8';
export const SCENES: Scene[] = (scenesData as Scene[]).map((s) => ({
  ...s,
  image: `${s.image}?v=${ASSET_V}`,
}));

export function pickRandomScene(excludeId?: string): Scene {
  const pool = excludeId && SCENES.length > 1 ? SCENES.filter((s) => s.id !== excludeId) : SCENES;
  return pool[Math.floor(Math.random() * pool.length)];
}

/** mm:ss.d (or s.d under a minute). */
export function formatTime(ms: number): string {
  const tenths = Math.max(0, Math.floor(ms / 100));
  const m = Math.floor(tenths / 600);
  const s = Math.floor((tenths % 600) / 10);
  const d = tenths % 10;
  return m > 0 ? `${m}:${String(s).padStart(2, '0')}.${d}` : `${s}.${d}s`;
}
