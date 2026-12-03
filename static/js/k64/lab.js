/*
  Three.js lab: the test scene for Sprint 2. Not used by the real site.
*/

import * as THREE from "three";

import { mesh, part, ring, roundedCyl } from "./geometry.js";
import { createStage } from "./stage.js";

const container = document.querySelector("[data-lab-stage]");
const stage = createStage(container);

// Still no lights, so MeshNormalMaterial for now
const material = new THREE.MeshNormalMaterial();

// A part, like the K64's adjustment collar: resting 2 units up, exploding 1 unit higher
const collar = part(stage.scene, "collar", [0, 2, 0], [0, 1, 0]);

// A bevelled disc, built by spinning an outline
mesh(roundedCyl(0.86, 0.36, 0.05), material, collar.group);

// Knurling: 150 thin ridges around the disc's edge
const ridges = ring(collar.group, 150, 0.862, 0, new THREE.BoxGeometry(0.016, 0.2, 0.018), material);

// A ring of 8 chunkier boxes underneath, twisted, like burr teeth
ring(collar.group, 8, 0.45, -0.3, new THREE.BoxGeometry(0.2, 0.06, 0.06), material, 1.0);

// Local vs world position: the ridge's position is relative to the collar group
const worldPosition = new THREE.Vector3();
console.log("Ridge local position:", ridges[0].position.toArray());
console.log("Ridge world position:", ridges[0].getWorldPosition(worldPosition).toArray());

stage.onFrame((delta, elapsed) => {
  // Spin the whole group: every child turns with it
  collar.group.rotation.y += delta * 0.4;

  // Move between home and home + offset, like a slow explode and reassemble
  const amount = (Math.sin(elapsed) + 1) / 2; // 0 → 1 → 0
  collar.group.position.copy(collar.home).addScaledVector(collar.offset, amount);
});

stage.start();