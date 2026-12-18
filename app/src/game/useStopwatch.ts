import { useCallback, useEffect, useRef, useState } from 'react';

/** Count-up stopwatch driven by requestAnimationFrame (smooth display). */
export function useStopwatch() {
  const [elapsedMs, setElapsed] = useState(0);
  const [running, setRunning] = useState(false);
  const startRef = useRef(0);
  const rafRef = useRef(0);

  const start = useCallback(() => {
    startRef.current = performance.now();
    setElapsed(0);
    setRunning(true);
    cancelAnimationFrame(rafRef.current);
    const tick = () => {
      setElapsed(performance.now() - startRef.current);
      rafRef.current = requestAnimationFrame(tick);
    };
    rafRef.current = requestAnimationFrame(tick);
  }, []);

  const stop = useCallback(() => {
    cancelAnimationFrame(rafRef.current);
    setRunning(false);
    const final = performance.now() - startRef.current;
    setElapsed(final);
    return final;
  }, []);

  const reset = useCallback(() => {
    cancelAnimationFrame(rafRef.current);
    setElapsed(0);
    setRunning(false);
  }, []);

  useEffect(() => () => cancelAnimationFrame(rafRef.current), []);

  return { elapsedMs, running, start, stop, reset };
}
