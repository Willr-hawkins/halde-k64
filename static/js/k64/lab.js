/*
  Three.js lab: the test scene for Sprint 2. Not used by the real site.
*/

import * as THREE from "three";

import { createStage } from "./stage.js";

const container = document.querySelector("[data-lab-stage]");
const stage = createStage(container);

// A mesh is a geometry (the shape) plus a material (the surface)
const geometry = new THREE.CylinderGeometry(0.75, 0.75, 2.56, 64);
const material = new THREE.MeshNormalMaterial();
const cylinder = new THREE.Mesh(geometry, material);

// CylinderGeometry is centred on its middle, so lift it by half its height to sit on y = 0
cylinder.position.y = 1.28;
stage.scene.add(cylinder);

// Turn slowly, so we can see the loop running. Speed is in radians per second.
stage.onFrame((delta) => {
  cylinder.rotation.y += delta * 0.6;
});

stage.start();