/*
  Drag to turn the model, with a slow auto-rotate that respects reduced motion.
*/

import { OrbitControls } from "three/addons/controls/OrbitControls.js";

import { prefersReducedMotion } from "./motion.js";

export function addControls(stage, { target = [0, 2.2, 0] } = {}) {
  const controls = new OrbitControls(stage.camera, stage.renderer.domElement);
  controls.target.set(...target);

  controls.enableDamping = true; // keeps gliding briefly after you let go
  controls.enableZoom = false; // scrolling must scroll the page, not zoom
  controls.enablePan = false;
  controls.minPolarAngle = 0.9; // can't look straight down...
  controls.maxPolarAngle = 1.62; // ...or from underneath
  controls.autoRotateSpeed = 0.8; // one turn every 75 seconds

  // Auto-rotate only if the visitor hasn't asked for reduced motion, and follow changes live
  const motionQuery = window.matchMedia("(prefers-reduced-motion: reduce)");
  controls.autoRotate = !prefersReducedMotion();
  motionQuery.addEventListener("change", (event) => {
    controls.autoRotate = !event.matches;
  });

  stage.onFrame((delta) => controls.update(delta));

  return controls;
}