/** Tiny WebAudio sound kit (no asset files). Safe no-ops if audio unavailable. */
let ctx: AudioContext | null = null;

function ac(): AudioContext | null {
  try {
    if (!ctx) {
      const Ctor = window.AudioContext || (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext;
      ctx = new Ctor();
    }
    if (ctx.state === 'suspended') void ctx.resume();
    return ctx;
  } catch {
    return null;
  }
}

function tone(freq: number, dur = 0.15, type: OscillatorType = 'sine', when = 0, gain = 0.14) {
  const c = ac();
  if (!c) return;
  const o = c.createOscillator();
  const g = c.createGain();
  o.type = type;
  o.frequency.value = freq;
  o.connect(g);
  g.connect(c.destination);
  const t = c.currentTime + when;
  g.gain.setValueAtTime(0.0001, t);
  g.gain.exponentialRampToValueAtTime(gain, t + 0.02);
  g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
  o.start(t);
  o.stop(t + dur + 0.03);
}

export const sound = {
  unlock() { ac(); },
  tick() { tone(523, 0.13, 'triangle'); },
  go() { [523, 659, 784].forEach((f, i) => tone(f, 0.22, 'triangle', i * 0.07, 0.18)); },
  done() { tone(740, 0.1, 'square', 0, 0.12); tone(520, 0.14, 'square', 0.09, 0.12); },
  pop() { tone(880, 0.08, 'sine', 0, 0.1); },
  win() { [523, 659, 784, 1046].forEach((f, i) => tone(f, 0.26, 'triangle', i * 0.09, 0.16)); },
};
