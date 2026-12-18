export interface FryBox {
  x: number; // normalized center 0..1 (left->right)
  y: number; // normalized center 0..1 (top->bottom)
  r?: number; // normalized radius (of image width)
}

export type TacoColor = 'gold' | 'blue' | 'red' | 'green' | 'purple' | 'pink';

export interface Scene {
  id: string;
  title: string;
  theme: string;
  fryCount: number;
  tacoColor?: TacoColor;
  image: string;
  fryBoxes: FryBox[];
}

export interface ScoreEntry {
  id?: string;
  name: string;
  sceneId: string;
  sceneTitle: string;
  timeMs: number;
  fryCount: number;
  createdAt?: unknown;
}

export type Phase = 'name' | 'intro' | 'countdown' | 'playing' | 'results' | 'leaderboard';
