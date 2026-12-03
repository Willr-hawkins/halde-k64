/*
  Small motion helpers used by the controls now and the exploded view later.
*/

export function prefersReducedMotion() {
    return window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  }
  
  // Straight line between a and b: t = 0 gives a, t = 1 gives b
  export function lerp(a, b, t) {
    return a + (b - a) * t;
  }
  
  // Keep a value between min and max
  export function clamp(value, min = 0, max = 1) {
    return Math.min(max, Math.max(min, value));
  }
  
  // Ease in and out: slow start, fast middle, slow end. Takes and returns 0 to 1.
  export function ease(t) {
    return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  }
  
  /*
    Move `current` towards `target` smoothly, the same on any frame rate.
    Higher `speed` catches up faster. Use it every frame:
      value = damp(value, target, 6, delta);
  */
  export function damp(current, target, speed, delta) {
    return lerp(current, target, 1 - Math.exp(-speed * delta));
  }