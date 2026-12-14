/*
  The 3D grinder in the home page hero.

  Desktop: drag to turn, slow auto-rotate, and a gentle tilt towards the pointer.
  Touch: no drag (so swiping always scrolls the page), just a slow spin.
  Reduced motion: no spin, no tilt, no rise-in; dragging still works on desktop.
*/

import * as THREE from "three";

import { addControls } from "./controls.js";
import { addLighting } from "./lighting.js";
import { createFinishTransition } from "./materials.js";
import { createGrinder } from "./model/grinder.js";
import { DRIFT, damp, easeOut, ENTER_SECONDS, prefersReducedMotion } from "./motion.js";
import { createStage } from "./stage.js";
import { pauseWhenHidden } from "./support.js";

const PIVOT_HEIGHT = 2.2; // tilt around the middle of the grinder, not its feet
const TILT = { turn: 0.22, lean: 0.07 }; // maximum tilt in radians
const RISE = { distance: 0.5, seconds: ENTER_SECONDS };

export function startHero({ container, events, data, initialFinish, rise = true, onReady }) {
  const stage = createStage(container);
  const lighting = addLighting(stage);
  const grinder = createGrinder(data);

  // Tilt group: the grinder hangs inside it so it tilts around its middle
  const tilt = new THREE.Group();
  tilt.position.y = PIVOT_HEIGHT;
  grinder.group.position.y = -PIVOT_HEIGHT;
  tilt.add(grinder.group);
  stage.scene.add(tilt);

  // Finishes ease from one to the next
  const finishes = createFinishTransition(grinder.materials);
  const startFinish = data.finishes.find((f) => f.slug === initialFinish) ?? grinder.defaultFinish;
  if (startFinish) finishes.set(startFinish, { instant: true });
  events.addEventListener("k64:finish", (event) => finishes.set(event.detail));

  const reducedMotion = prefersReducedMotion();
  const finePointer = window.matchMedia("(hover: hover) and (pointer: fine)").matches;

  // Desktop gets drag controls (with their own slow auto-rotate); touch screens just spin
  const controls = finePointer ? addControls(stage) : null;
  if (controls) controls.autoRotate = !reducedMotion;

  // Pointer tilt, desktop only
  const pointer = { x: 0, y: 0 };
  if (finePointer && !reducedMotion) {
    window.addEventListener("pointermove", (event) => {
      pointer.x = (event.clientX / window.innerWidth) * 2 - 1; // -1 left, 1 right
      pointer.y = (event.clientY / window.innerHeight) * 2 - 1; // -1 top, 1 bottom
    });
  }

  // Rise in once, the first time it's drawn
  let riseTime = reducedMotion || !rise ? RISE.seconds : 0;

  stage.onFrame((delta) => {
    finishes.update(delta);

    if (!controls && !reducedMotion) {
      grinder.group.rotation.y += delta * ((Math.PI * 2) / 75); // one turn every 75 seconds
    }

    tilt.rotation.y = damp(tilt.rotation.y, pointer.x * TILT.turn, DRIFT, delta);
    tilt.rotation.x = damp(tilt.rotation.x, pointer.y * TILT.lean, DRIFT, delta);

    riseTime = Math.min(RISE.seconds, riseTime + delta);
    const risen = easeOut(riseTime / RISE.seconds);
    tilt.position.y = PIVOT_HEIGHT - RISE.distance * (1 - risen);
    lighting.contactShadow.material.opacity = risen;
  });

  // Tell the page once the first frame has been drawn, so the poster can fade out
  const stopWaiting = stage.onFrame(() => {
    stopWaiting();
    requestAnimationFrame(onReady);
  });

  pauseWhenHidden(stage, container);
  return { stage, grinder };
}