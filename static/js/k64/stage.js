/*
  The stage: renderer, scene and camera for one container element.

  It knows nothing about what's in the scene. Other modules add objects to
  stage.scene and register per-frame work with stage.onFrame().
*/

import * as THREE from "three";

// A slightly wider lens on narrow screens, so the whole grinder fits
const responsiveFov = (width) => (width < 600 ? 40 : 32);

export function createStage(container, { fov = responsiveFov, cameraPosition = [7, 4.6, 10], target = [0, 2.2, 0] } = {}) {
  // Renderer: draws the scene onto a <canvas>
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  container.append(renderer.domElement);

  // Scene: the container for everything that gets drawn
  const scene = new THREE.Scene();

  // Camera: where we look from, and how wide the view is
  const camera = new THREE.PerspectiveCamera(32, 1, 0.1, 100);
  camera.position.set(...cameraPosition);
  camera.lookAt(...target);

  // Keep the drawing buffer and the camera's aspect ratio matched to the container
  function resize(width, height) {
    if (width === 0 || height === 0) return;
    renderer.setSize(width, height, false);
    camera.aspect = width / height;
    camera.fov = typeof fov === "function" ? fov(width) : fov;
    camera.updateProjectionMatrix();
  }

  resize(container.clientWidth, container.clientHeight);

  const resizeObserver = new ResizeObserver(([entry]) => {
    resize(entry.contentRect.width, entry.contentRect.height);
  });
  resizeObserver.observe(container);

  // Render loop: run every registered update, then draw one frame
  const updates = new Set();
  const timer = new THREE.Timer();
  timer.connect(document);

  function frame(timestamp) {
    timer.update(timestamp);
    const delta = timer.getDelta();
    const elapsed = timer.getElapsed();

    for (const update of updates) {
      update(delta, elapsed);
    }

    renderer.render(scene, camera);
  }

  return {
    renderer,
    scene,
    camera,

    // Register a function to run every frame. Returns a function that removes it.
    onFrame(update) {
      updates.add(update);
      return () => updates.delete(update);
    },

    start() {
      renderer.setAnimationLoop(frame);
    },

    stop() {
      renderer.setAnimationLoop(null);
    },

    dispose() {
      renderer.setAnimationLoop(null);
      resizeObserver.disconnect();
      timer.dispose();
      renderer.dispose();
      renderer.domElement.remove();
    },
  };
}