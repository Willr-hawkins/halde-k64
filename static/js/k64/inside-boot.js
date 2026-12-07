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
  const cards = [...section.querySelectorAll("[data-part-card]")];
  const desktop = window.matchMedia("(min-width: 64rem)");

  // The line on screen that counts as "reading here": the middle on desktop,
  // lower down on phones, where the cards sit below the sticky grinder
  const readingLine = () => window.innerHeight * (desktop.matches ? 0.5 : 0.75);

  // 0 at the start of the cards, 1 at the end. Native scrolling is never changed.
  function scrollProgress() {
    const rect = track.getBoundingClientRect();
    return clamp((readingLine() - rect.top) / rect.height);
  }

  // Mark the card nearest the reading line as active
  function highlightCard() {
    const line = readingLine();
    let nearest = null;
    let nearestDistance = Infinity;
    for (const card of cards) {
      const rect = card.getBoundingClientRect();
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