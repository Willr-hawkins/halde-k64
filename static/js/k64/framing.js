/*
  Keeps the whole grinder in shot as it comes apart.

  The camera never comes closer than the approved framing. As the parts rise,
  it re-centres on the middle of the model's height and pulls back just far
  enough for every part to fit, on any screen shape.
*/

import * as THREE from "three";

export function createFraming(stage, controls, grinder, { margin = 1.1, padding = 25 } = {}) {
  const { camera } = stage;

  // The approved framing: the distance from the camera to the target when the page loads
  const minimumDistance = camera.position.distanceTo(controls.target);
  const axis = controls.target.clone(); // the grinder's vertical centre line

  // Height and widest footprint (measured from the centre line) at a given explode amount
  function measure(amount) {
    grinder.setExplode(amount);
    const box = new THREE.Box3().setFromObject(grinder.group);
    grinder.setExplode(0);
    const reachX = Math.max(Math.abs(box.min.x - axis.x), Math.abs(box.max.x - axis.x));
    const reachZ = Math.max(Math.abs(box.min.z - axis.z), Math.abs(box.max.z - axis.z));
    return {
      middle: (box.min.y + box.max.y) / 2,
      height: box.max.y - box.min.y,
      width: 2 * Math.hypot(reachX, reachZ), // widest it can look from any side as it turns
    };
  }

  const assembled = measure(0);
  const exploded = measure(1);
  const direction = new THREE.Vector3();

  // amount: 0 = assembled, 1 = exploded (already eased)
  return function frame(amount) {
    const lerp = (a, b) => THREE.MathUtils.lerp(a, b, amount);
    const middle = lerp(assembled.middle, exploded.middle);
    const height = lerp(assembled.height, exploded.height);
    const width = lerp(assembled.width, exploded.width);

    // Distance needed to fit the height in the vertical view and the width in the horizontal view
    const verticalFov = THREE.MathUtils.degToRad(camera.fov);
    const horizontalFov = 2 * Math.atan(Math.tan(verticalFov / 2) * camera.aspect);
    const fitHeight = height / 2 / Math.tan(verticalFov / 2);
    const fitWidth = width / 2 / Math.tan(horizontalFov / 2);
    // Extra pull-back so there are at least `padding` pixels clear above and below the model
    const canvasHeight = stage.renderer.domElement.clientHeight || 1;
    const paddingScale = canvasHeight / Math.max(canvasHeight - padding * 2, 1);
    const distance = Math.max(minimumDistance, Math.max(fitHeight, fitWidth) * margin * paddingScale);

    // Keep the angle the visitor has turned to; only move the target up the centre line and change the distance
    direction.subVectors(camera.position, controls.target).normalize();
    controls.target.set(axis.x, lerp(axis.y, middle), axis.z);
    camera.position.copy(controls.target).addScaledVector(direction, distance);
  };
}