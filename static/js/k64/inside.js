/*
  The exploded view: the grinder comes apart part by part as you scroll
  through the callout cards, and numbered pins follow each part on screen.

  Each part comes apart in step with its own card (timings measured by
  inside-boot.js), using its explode offset from the database. The model eases
  towards the scroll position, so fast scrolling never makes it jump.
*/

import * as THREE from "three";

import { createFraming } from "./framing.js";
import { addLighting } from "./lighting.js";
import { ANCHORS, createGrinder } from "./model/grinder.js";
import { clamp, damp, ease, FOLLOW } from "./motion.js";
import { createStage } from "./stage.js";
import { pauseWhenHidden } from "./support.js";

const PIN_GAP = 6; // minimum pixels between pins, so they never overlap

export function startInside({ section, container, data, initialFinish, scrollProgress, partTimings, reducedMotion, onReady }) {
  const stage = createStage(container);
  const lighting = addLighting(stage);
  const grinder = createGrinder(data);
  stage.scene.add(grinder.group);

  // Follow the finish picked in the hero
  if (initialFinish) grinder.setFinish(initialFinish);
  document.addEventListener("k64:finish", (event) => grinder.setFinish(event.detail.slug));

  // A fixed viewpoint (no dragging here: scrolling is the interaction)
  const view = { target: new THREE.Vector3(0, 2.2, 0) };
  // Extra room top and bottom: the cup swings towards the camera, which makes it look lower on screen.
  // Phones get a tighter frame, so the grinder fills the smaller stage.
  const phone = !window.matchMedia("(min-width: 64rem)").matches;
  const frameGrinder = createFraming(stage, view, grinder, phone ? { margin: 1.04, padding: 20 } : { margin: 1.15, padding: 48 });

  const parts = data.parts
    .filter((p) => grinder.parts[p.key])
    .map((p) => ({
      ...grinder.parts[p.key],
      key: p.key,
      anchor: ANCHORS[p.key] ?? [0.7, 0],
      pin: section.querySelector(`[data-pin="${p.key}"]`),
      amount: 0,
    }));

  let progress = reducedMotion ? 1 : 0;

  const world = new THREE.Vector3();
  const right = new THREE.Vector3();

  stage.onFrame((delta) => {
    const target = reducedMotion ? 1 : scrollProgress();
    progress = reducedMotion ? 1 : damp(progress, target, FOLLOW, delta);

    // Each part moves during its own slice of the scroll, lined up with its card
    const timings = partTimings();
    let furthest = 0;
    for (const part of parts) {
      const { start, end } = timings[part.key] ?? { start: 0, end: 1 };
      part.amount = ease(clamp((progress - start) / Math.max(end - start, 0.001)));
      part.group.position.copy(part.home).addScaledVector(part.offset, part.amount);
      furthest = Math.max(furthest, part.amount);
    }

    // Pull the camera back as soon as the first part leaves, so nothing goes out of shot
    frameGrinder(furthest);
    stage.camera.lookAt(view.target);
    stage.camera.updateMatrixWorld();
    lighting.contactShadow.material.opacity = 1 - furthest * 0.35;

    placePins();
  });

  // Project each part's anchor point to the screen and move its pin there
  function placePins() {
    const width = container.clientWidth;
    const height = container.clientHeight;
    right.setFromMatrixColumn(stage.camera.matrixWorld, 0);
    grinder.group.updateMatrixWorld();

    const placed = [];
    for (const part of parts) {
      if (!part.pin) continue;

      part.group.getWorldPosition(world);
      world.y += part.anchor[1];
      world.addScaledVector(right, part.anchor[0]);
      world.project(stage.camera);

      const pinWidth = part.pin.offsetWidth;
      const pinHeight = part.pin.offsetHeight;
      const x = clamp((world.x * 0.5 + 0.5) * width, 0, width - pinWidth);
      const y = clamp((-world.y * 0.5 + 0.5) * height - pinHeight / 2, 0, height - pinHeight);
      const visible = clamp((part.amount - 0.55) / 0.35);

      placed.push({ pin: part.pin, x, y, height: pinHeight, visible });
    }

    // Push pins apart from top to bottom so they never overlap
    placed.sort((a, b) => a.y - b.y);
    for (let i = 1; i < placed.length; i++) {
      const above = placed[i - 1];
      placed[i].y = Math.max(placed[i].y, above.y + above.height + PIN_GAP);
    }

    for (const { pin, x, y, visible } of placed) {
      pin.style.transform = `translate(${x}px, ${y}px)`;
      pin.style.opacity = visible;
      pin.style.setProperty("--line", visible);
    }
  }

  // Tell the page once the first frame has been drawn, so the illustration can fade out
  const stopWaiting = stage.onFrame(() => {
    stopWaiting();
    requestAnimationFrame(onReady);
  });

  pauseWhenHidden(stage, container);
  return { stage, grinder };
}