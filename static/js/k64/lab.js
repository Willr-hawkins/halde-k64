/*
  Three.js lab: the full K64 with finish buttons and an explode slider. Not used by the real site.
*/

import { addControls } from "./controls.js";
import { addLighting } from "./lighting.js";
import { createFraming } from "./framing.js";
import { createGrinder } from "./model/grinder.js";
import { damp, ease, FOLLOW, prefersReducedMotion } from "./motion.js";
import { createStage } from "./stage.js";
import { pauseWhenHidden } from "./support.js";

export function startLab(container) {
  const data = JSON.parse(document.getElementById("grinder-data").textContent);

  const stage = createStage(container);
  const lighting = addLighting(stage);
  const controls = addControls(stage);

  const grinder = createGrinder(data);
  stage.scene.add(grinder.group);
  const frameGrinder = createFraming(stage, controls, grinder);

  // Finish buttons
  const buttons = document.querySelectorAll("[data-finish]");
  function showFinish(slug) {
    grinder.setFinish(slug);
    buttons.forEach((button) => button.setAttribute("aria-pressed", String(button.dataset.finish === slug)));
  }
  buttons.forEach((button) => button.addEventListener("click", () => showFinish(button.dataset.finish)));
  if (grinder.defaultFinish) showFinish(grinder.defaultFinish.slug);

  // Explode slider: the model eases towards the slider's value
  const slider = document.querySelector("[data-explode]");
  let target = 0;
  let amount = 0;
  slider?.addEventListener("input", () => {
    target = slider.value / 100;
  });

  stage.onFrame((delta) => {
    amount = prefersReducedMotion() ? target : damp(amount, target, FOLLOW, delta);
    const eased = ease(amount);
    grinder.setExplode(eased);
    frameGrinder(eased); // pull back and re-centre so every part stays in shot
    lighting.contactShadow.material.opacity = 1 - eased * 0.35;
  });

  // Draw calls and triangles for one frame, logged once for the performance check
  setTimeout(() => {
    stage.renderer.render(stage.scene, stage.camera);
    const { calls, triangles } = stage.renderer.info.render;
    console.log(`K64: ${calls} draw calls, ${triangles.toLocaleString()} triangles per frame`);
  }, 1000);

  pauseWhenHidden(stage, container);
}