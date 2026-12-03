/*
  Dev check: proves the import map resolves Three.js and our three addons.
  Not used by the real site.
*/

import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";

const addons = [OrbitControls, RoomEnvironment, RoundedBoxGeometry].map((addon) => addon.name);
const message = `Three.js r${THREE.REVISION} loaded, with ${addons.join(", ")}.`;

console.log(message);

const status = document.querySelector("[data-three-status]");
if (status) {
  status.textContent = message;
}