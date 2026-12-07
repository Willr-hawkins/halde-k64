/*
  The grind dial. Pick a brew method, drag the marker, tap the track or use the
  arrow keys: the marker moves, the method name updates and the grounds resize.
  Dragging is stepless; letting go settles on the nearest brew method.
*/

import { clamp, lerp, prefersReducedMotion } from "./motion.js";
import { createParticles } from "./particles.js";

// Typical particle size in microns → drawn size in pixels
const toPixels = (microns) => 2.5 + microns * 0.027;

const section = document.querySelector("[data-grind]");
const track = section?.querySelector("[data-grind-track]");

if (track) {
  const marker = section.querySelector("[data-grind-marker]");
  const nameElement = section.querySelector("[data-grind-name]");
  const descriptionElement = section.querySelector("[data-grind-description]");
  const sizeElement = section.querySelector("[data-grind-size]");
  const buttons = [...section.querySelectorAll("[data-method]")];

  // Brew methods from the buttons, finest first
  const methods = buttons
    .map((button) => ({
      button,
      position: Number(button.dataset.position),
      size: Number(button.dataset.size),
      name: button.dataset.name,
      description: button.dataset.description,
    }))
    .sort((a, b) => a.position - b.position);

  const particles = createParticles(section.querySelector("[data-grind-canvas]"), {
    size: toPixels(methods[0].size),
    reducedMotion: prefersReducedMotion(),
  });

  let current = null;

  // The method closest to a dial position
  function nearest(position) {
    return methods.reduce((best, method) =>
      Math.abs(method.position - position) < Math.abs(best.position - position) ? method : best,
    );
  }

  // Particle size between two methods, for in-between dial positions
  function sizeAt(position) {
    if (position <= methods[0].position) return methods[0].size;
    for (let i = 1; i < methods.length; i++) {
      const a = methods[i - 1];
      const b = methods[i];
      if (position <= b.position) {
        const t = (position - a.position) / (b.position - a.position || 1);
        return lerp(a.size, b.size, t);
      }
    }
    return methods.at(-1).size;
  }

  // Move the marker to a position (0 = finest, 1 = coarsest)
  function setPosition(position) {
    marker.style.left = `${position * 100}%`;
    marker.setAttribute("aria-valuenow", Math.round(position * 100));
    particles.setSize(toPixels(sizeAt(position)));
    showMethod(nearest(position));
  }

  // Update the name, description and buttons, only when the method changes
  function showMethod(method) {
    if (method === current) return;
    current = method;
    nameElement.textContent = method.name;
    descriptionElement.textContent = method.description;
    sizeElement.textContent = method.size;
    marker.setAttribute("aria-valuetext", `${method.name}, ${method.description.toLowerCase()}`);
    methods.forEach((m) => m.button.setAttribute("aria-pressed", String(m === method)));
  }

  function select(method) {
    setPosition(method.position);
  }

  // Ticks under the track, one per method
  section.querySelectorAll("[data-grind-tick]").forEach((tick) => {
    tick.style.left = `${Number(tick.dataset.grindTick) * 100}%`;
  });

  // Buttons
  methods.forEach((method) => method.button.addEventListener("click", () => select(method)));

  // Keyboard on the marker, as an accessible slider stepping between methods
  marker.addEventListener("keydown", (event) => {
    const index = methods.indexOf(current);
    const moves = {
      ArrowLeft: index - 1,
      ArrowDown: index - 1,
      ArrowRight: index + 1,
      ArrowUp: index + 1,
      Home: 0,
      End: methods.length - 1,
    };
    if (!(event.key in moves)) return;
    event.preventDefault();
    select(methods[clamp(moves[event.key], 0, methods.length - 1)]);
  });

  // Dragging and tapping the track
  const positionFrom = (event) => {
    const rect = track.getBoundingClientRect();
    return clamp((event.clientX - rect.left) / rect.width);
  };

  track.addEventListener("pointerdown", (event) => {
    if (event.button !== 0) return;
    track.setPointerCapture(event.pointerId);
    marker.setAttribute("data-dragging", "");
    setPosition(positionFrom(event));
  });

  track.addEventListener("pointermove", (event) => {
    if (marker.hasAttribute("data-dragging")) setPosition(positionFrom(event));
  });

  const release = (event) => {
    if (!marker.hasAttribute("data-dragging")) return;
    marker.removeAttribute("data-dragging");
    select(nearest(positionFrom(event)));
  };
  track.addEventListener("pointerup", release);
  track.addEventListener("pointercancel", release);

  // Start on the method marked in the HTML
  const start = methods.find((m) => m.button.getAttribute("aria-pressed") === "true") ?? methods[0];
  select(start);
  track.setAttribute("data-ready", "");
}