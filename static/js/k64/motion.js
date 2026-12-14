/*
  Small motion helpers shared by the 3D scenes, the exploded view and the grind dial.
  The numbers here match the CSS motion tokens: see docs/ANIMATION_PLAN.md.
*/

// How quickly things catch up with what they follow, for damp()
export const FOLLOW = 8; // scroll position, finish changes: responsive but never jumpy
export const DRIFT = 4; // the hero's lean towards the pointer: deliberately lazy

// "enter" in the CSS (700 ms): the hero grinder rising in, to match the headline text
export const ENTER_SECONDS = 0.7;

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
// For motion scrubbed by scroll, where the part is both leaving and arriving (CSS --ease-in-out).
export function ease(t) {
  return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
}

// Ease out: fast start, gentle landing. Takes and returns 0 to 1.
// For things arriving on their own, like the hero rise (close to CSS --ease-out).
export function easeOut(t) {
  return 1 - Math.pow(1 - t, 3);
}

/*
  Move `current` towards `target` smoothly, the same on any frame rate.
  Higher `speed` catches up faster. Use it every frame:
    value = damp(value, target, 6, delta);
*/
export function damp(current, target, speed, delta) {
  return lerp(current, target, 1 - Math.exp(-speed * delta));
}

/*
  A spring: like damp, but it carries speed, so it overshoots a little and
  settles. Keep one state object per value and call it every frame:
    const size = { value: 10, velocity: 0 };
    spring(size, target, delta);
  Returns true once the spring has come to rest on the target.
*/
export function spring(state, target, delta, { stiffness = 170, damping = 16 } = {}) {
  // Small fixed steps keep it stable on slow frames
  const steps = Math.max(1, Math.ceil(delta / (1 / 240)));
  const step = delta / steps;
  for (let i = 0; i < steps; i++) {
    const force = stiffness * (target - state.value) - damping * state.velocity;
    state.velocity += force * step;
    state.value += state.velocity * step;
  }

  const resting = Math.abs(target - state.value) < 0.005 && Math.abs(state.velocity) < 0.005;
  if (resting) {
    state.value = target;
    state.velocity = 0;
  }
  return resting;
}