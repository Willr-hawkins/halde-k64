/*
  Three.js lab: the test scene for Sprint 2. Not used by the real site.
*/

import * as THREE from "three";

import { addControls } from "./controls.js";
import { mesh, part, ring, roundedCyl } from "./geometry.js";
import { addLighting } from "./lighting.js";
import { createMaterials, setFinish } from "./materials.js";
import { createStage } from "./stage.js";
import { pauseWhenHidden } from "./support.js";

export function startLab(container) {
  const finishes = JSON.parse(document.getElementById("finish-data").textContent);

  const stage = createStage(container);
  addLighting(stage);
  addControls(stage);
  const materials = createMaterials();

  // A simplified K64: body, adjustment collar and lid
  const model = new THREE.Group();
  stage.scene.add(model);

  const body = part(model, "body", [0, 0, 0], [0, 0, 0]);
  mesh(roundedCyl(0.75, 2.56, 0.12), materials.body, body.group, 0, 1.28, 0);

  const collar = part(model, "collar", [0, 2.74, 0], [0, 0.6, 0]);
  mesh(roundedCyl(0.86, 0.36, 0.05), materials.brushed, collar.group);
  ring(collar.group, 150, 0.862, -0.02, new THREE.BoxGeometry(0.016, 0.2, 0.018), materials.brushed);
  mesh(new THREE.BoxGeometry(0.03, 0.006, 0.16), materials.amber, collar.group, 0, 0.182, 0.74);

  const lid = part(model, "lid", [0, 3.04, 0], [0, 1.2, 0]);
  mesh(roundedCyl(0.72, 0.16, 0.05), materials.black, lid.group);
  mesh(roundedCyl(0.32, 0.04, 0.012), materials.body, lid.group, 0, 0.085, 0);

  // Finish buttons: apply a finish from the database and mark it pressed
  const buttons = document.querySelectorAll("[data-finish]");

  function applyFinish(slug) {
    const finish = finishes.find((f) => f.slug === slug);
    if (!finish) return;
    setFinish(materials, finish);
    buttons.forEach((button) => button.setAttribute("aria-pressed", String(button.dataset.finish === slug)));
  }

  buttons.forEach((button) => button.addEventListener("click", () => applyFinish(button.dataset.finish)));
  applyFinish((finishes.find((f) => f.is_default) ?? finishes[0])?.slug);

  pauseWhenHidden(stage, container);
}