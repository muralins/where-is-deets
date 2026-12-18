import {
  collection, addDoc, getDocs, query, where, orderBy, limit, serverTimestamp,
} from 'firebase/firestore';
import { db, ensureSignedIn } from '../firebase';
import type { ScoreEntry } from './types';

const COL = 'scores';

export async function saveScore(entry: ScoreEntry): Promise<void> {
  if (!db) return;
  await ensureSignedIn();
  await addDoc(collection(db, COL), {
    name: entry.name.slice(0, 24),
    sceneId: entry.sceneId,
    sceneTitle: entry.sceneTitle,
    timeMs: Math.max(1, Math.round(entry.timeMs)),
    fryCount: entry.fryCount,
    createdAt: serverTimestamp(),
  });
}

export async function sceneLeaderboard(sceneId: string, max = 8): Promise<ScoreEntry[]> {
  if (!db) return [];
  const q = query(
    collection(db, COL),
    where('sceneId', '==', sceneId),
    orderBy('timeMs', 'asc'),
    limit(max),
  );
  const snap = await getDocs(q);
  return snap.docs.map((d) => ({ id: d.id, ...(d.data() as ScoreEntry) }));
}

export async function overallLeaderboard(max = 8): Promise<ScoreEntry[]> {
  if (!db) return [];
  const q = query(collection(db, COL), orderBy('timeMs', 'asc'), limit(max));
  const snap = await getDocs(q);
  return snap.docs.map((d) => ({ id: d.id, ...(d.data() as ScoreEntry) }));
}
