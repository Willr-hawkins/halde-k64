/*
  Coffee grounds on a 2D canvas. Each ground is an irregular blob that drifts
  slightly. Changing the size springs the grounds to the new size, and the
  number of grounds adjusts so the box stays about as full.

  Sharp on retina screens, redrawn when its box resizes, paused when off-screen,
  and still (no drift, no spring) for visitors who prefer reduced motion.
*/

import { clamp, spring } from "./motion.js";

const MAX_GROUNDS = 420;
const COVERAGE = 0.2; // share of the box the grounds cover
const BROWNS = ["#6B4A33", "#4E3524", "#8A6243", "#5C3F2B"];
const CORNERS = 7; // points around each ground's outline

// Seeded random numbers, so the grounds land in the same places on every visit
function seeded(seed) {
  return () => {
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function makeGrounds() {
  const random = seeded(64);
  // An evenly spread sequence: any first N points cover the box without clumping
  const g = 1.32471795724474602596;
  return Array.from({ length: MAX_GROUNDS }, (_, i) => ({
    x: (0.5 + (i + 1) / g) % 1,
    y: (0.5 + (i + 1) / (g * g)) % 1,
    jitterX: random() - 0.5,
    jitterY: random() - 0.5,
    scale: 0.7 + random() * 0.6,
    colour: BROWNS[Math.floor(random() * BROWNS.length)],
    angle: random() * Math.PI * 2,
    spin: (random() - 0.5) * 0.4,
    phase: random() * Math.PI * 2,
    wander: 0.4 + random() * 0.6,
    outline: Array.from({ length: CORNERS }, () => 0.72 + random() * 0.42),
  }));
}

export function createParticles(canvas, { size, reducedMotion }) {
  const context = canvas.getContext("2d");
  const grounds = makeGrounds();
  const current = { value: size, velocity: 0 };

  let target = size;
  let width = 0;
  let height = 0;
  let time = 0;
  let visible = false;
  let frame = null;
  let last = 0;

  function resize() {
    const ratio = Math.min(window.devicePixelRatio || 1, 2);
    width = canvas.clientWidth;
    height = canvas.clientHeight;
    canvas.width = Math.round(width * ratio);
    canvas.height = Math.round(height * ratio);
    context.setTransform(ratio, 0, 0, ratio, 0, 0);
    draw();
  }

  function drawGround(ground, x, y, radius) {
    context.save();
    context.translate(x, y);
    context.rotate(ground.angle + time * ground.spin);
    context.beginPath();
    // A smooth closed blob through the outline points
    const points = ground.outline.map((r, i) => {
      const a = (i / CORNERS) * Math.PI * 2;
      return [Math.cos(a) * r * radius, Math.sin(a) * r * radius];
    });
    for (let i = 0; i < CORNERS; i++) {
      const [x1, y1] = points[i];
      const [x2, y2] = points[(i + 1) % CORNERS];
      const midX = (x1 + x2) / 2;
      const midY = (y1 + y2) / 2;
      if (i === 0) context.moveTo(midX, midY);
      else context.quadraticCurveTo(x1, y1, midX, midY);
    }
    const [x0, y0] = points[0];
    const [x1, y1] = points[1];
    context.quadraticCurveTo(x0, y0, (x0 + x1) / 2, (y0 + y1) / 2);
    context.fillStyle = ground.colour;
    context.fill();
    context.restore();
  }

  function draw() {
    context.clearRect(0, 0, width, height);
    const diameter = Math.max(current.value, 1);
    // Fewer, bigger grounds as the grind gets coarser; fade the last one in or out
    const count = clamp((width * height * COVERAGE) / (diameter * diameter), 0, MAX_GROUNDS);
    const pad = diameter;
    // Nudge each ground off the even grid by up to about its own size, so coarse grinds don't line up
    const jitter = diameter * 1.8;

    for (let i = 0; i < Math.ceil(count); i++) {
      const ground = grounds[i];
      const drift = reducedMotion ? 0 : 2.5 * ground.wander;
      const x = pad + ground.x * (width - pad * 2) + ground.jitterX * jitter + Math.sin(time * 0.6 * ground.wander + ground.phase) * drift;
      const y = pad + ground.y * (height - pad * 2) + ground.jitterY * jitter + Math.cos(time * 0.5 * ground.wander + ground.phase) * drift;
      context.globalAlpha = clamp(count - i);
      drawGround(ground, x, y, (diameter * ground.scale) / 2);
    }
    context.globalAlpha = 1;
  }

  function tick(now) {
    const delta = Math.min((now - last) / 1000, 1 / 20);
    last = now;
    time += delta;
    spring(current, target, delta);
    draw();
    frame = visible ? requestAnimationFrame(tick) : null;
  }

  function start() {
    if (reducedMotion || frame !== null || !visible) return;
    last = performance.now();
    frame = requestAnimationFrame(tick);
  }

  // Only animate while the box is on screen
  new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting;
    if (visible) start();
  }).observe(canvas);

  new ResizeObserver(resize).observe(canvas);

  return {
    setSize(next) {
      target = next;
      if (reducedMotion) {
        current.value = next;
        draw();
      }
    },
  };
}