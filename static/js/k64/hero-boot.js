/*
  Home page hero. Wires up the finish swatches (which work on the SVG poster
  even without 3D), then loads Three.js only once the hero is on screen and
  the browser can run it. Imports nothing from Three.js itself.
*/

import { hasWebGL } from "./support.js";

const hero = document.querySelector("[data-hero]");

if (hero) {
  const data = JSON.parse(document.getElementById("grinder-data").textContent);
  const stageElement = hero.querySelector("[data-hero-stage]");
  const poster = hero.querySelector("[data-hero-poster]");
  const nameLabel = hero.querySelector("[data-finish-name]");
  const swatches = hero.querySelectorAll("[data-finish-swatch]");

  // Swatches: update the buttons, the label, the poster, and tell the 3D model (if loaded)
  function selectFinish(slug) {
    const finish = data.finishes.find((f) => f.slug === slug);
    if (!finish) return;

    swatches.forEach((swatch) => swatch.setAttribute("aria-pressed", String(swatch.dataset.finishSwatch === slug)));
    if (nameLabel) nameLabel.textContent = finish.name;
    stageElement.setAttribute("aria-label", `The Halde K64 espresso grinder in ${finish.name}`);
    poster?.querySelectorAll("[data-poster-body]").forEach((shape) => shape.setAttribute("fill", finish.body_colour));

    hero.dispatchEvent(new CustomEvent("k64:finish", { detail: finish, bubbles: true }));
  }

  swatches.forEach((swatch) => swatch.addEventListener("click", () => selectFinish(swatch.dataset.finishSwatch)));

  // 3D: load only when the hero is (nearly) on screen and WebGL is available
  if (data.finishes.length > 0 && hasWebGL()) {
    const observer = new IntersectionObserver(
      ([entry]) => {
        if (!entry.isIntersecting) return;
        observer.disconnect();

        import("./hero.js")
          .then(({ startHero }) => {
            const current = hero.querySelector('[data-finish-swatch][aria-pressed="true"]')?.dataset.finishSwatch;
            startHero({
              container: stageElement,
              events: hero,
              data,
              initialFinish: current,
              onReady: () => stageElement.setAttribute("data-ready", ""),
            });
          })
          .catch((error) => console.error("3D failed to load; keeping the poster.", error));
      },
      { rootMargin: "200px" },
    );
    observer.observe(stageElement);
  }
}