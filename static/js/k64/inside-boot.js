/*
  "Inside the K64" section. Highlights the callout card you're reading, then
  loads the 3D exploded view only once the section is near and the browser
  can run it. Imports nothing from Three.js itself.
*/

import { clamp, prefersReducedMotion } from "./motion.js";
import { hasWebGL } from "./support.js";

const section = document.querySelector("[data-inside]");

if (section) {
  const data = JSON.parse(document.getElementById("grinder-data").textContent);
  const track = section.querySelector("[data-inside-track]");
  const stageElement = section.querySelector("[data-inside-stage]");
  const sticky = section.querySelector("[data-inside-sticky]");
  const cards = [...section.querySelectorAll("[data-part-card]")];
  const desktop = window.matchMedia("(min-width: 64rem)");

  // The line on screen that counts as "reading here": the middle on desktop,
  // and the middle of the space under the sticky grinder (the top 60%) on phones
  const readingLine = () => window.innerHeight * (desktop.matches ? 0.5 : 0.8);

  // 0 at the start of the cards, 1 at the end. Native scrolling is never changed.
  function scrollProgress() {
    const rect = track.getBoundingClientRect();
    return clamp((readingLine() - rect.top) / rect.height);
  }

  // Mark the card nearest the reading line as active. On phones, also mark
  // cards that have slid fully behind the sticky grinder, so the CSS can hide
  // them: otherwise they'd show above it, behind the status bar.
  function highlightCard() {
    const line = readingLine();
    const stageBottom = desktop.matches ? -Infinity : sticky.getBoundingClientRect().bottom;
    let nearest = null;
    let nearestDistance = Infinity;
    for (const card of cards) {
      const rect = card.getBoundingClientRect();
      card.toggleAttribute("data-behind", rect.bottom <= stageBottom);
      const distance = Math.abs(rect.top + rect.height / 2 - line);
      if (distance < nearestDistance) {
        nearest = card;
        nearestDistance = distance;
      }
    }
    cards.forEach((card) => card.toggleAttribute("data-active", card === nearest));
  }

  window.addEventListener("scroll", highlightCard, { passive: true });
  highlightCard();

  /*
    When each part comes apart, in the same 0–1 units as scrollProgress().
    A part starts moving as the card before it passes the reading line, and is
    fully out and labelled by the time its own card lights up (halfway between
    the two). Measured from the real card positions, and again whenever the
    layout changes size.
  */
  const FINISH_AT = 0.6; // share of the gap between two cards

  function measureTimings() {
    const height = track.offsetHeight || 1;
    const centres = cards.map((card) => (card.offsetTop + card.offsetHeight / 2) / height);
    const timings = {};
    centres.forEach((centre, index) => {
      const gap = index > 0 ? centre - centres[index - 1] : (centres[1] ?? 1) - centre;
      const start = Math.max(0, centre - gap);
      timings[cards[index].dataset.partCard] = { start, end: start + (centre - start) * FINISH_AT };
    });
    return timings;
  }

  let timings = measureTimings();
  new ResizeObserver(() => {
    timings = measureTimings();
  }).observe(track);

  if (data.parts.length > 0 && hasWebGL()) {
    const observer = new IntersectionObserver(
      ([entry]) => {
        if (!entry.isIntersecting) return;
        observer.disconnect();

        import("./inside.js")
          .then(({ startInside }) => {
            const current = document.querySelector('[data-finish-swatch][aria-pressed="true"]')?.dataset.finishSwatch;
            startInside({
              section,
              container: stageElement,
              data,
              initialFinish: current,
              scrollProgress,
              partTimings: () => timings,
              reducedMotion: prefersReducedMotion(),
              onReady: () => stageElement.setAttribute("data-ready", ""),
            });
          })
          .catch((error) => console.error("3D failed to load; keeping the illustration.", error));
      },
      { rootMargin: "400px" },
    );
    observer.observe(stageElement);
  }
}