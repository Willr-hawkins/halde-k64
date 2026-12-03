/*
  Copies the parts of Three.js we use from node_modules into static/vendor/three/,
  so Django serves them like any other static file.

  Run after changing the three version in package.json:
    npm install
    npm run vendor:three
*/

import { cpSync, mkdirSync, rmSync } from "node:fs";
import { dirname, join } from "node:path";

const source = "node_modules/three";
const target = "static/vendor/three";

// [path inside the three package, path inside static/vendor/three]
const files = [
  ["LICENSE", "LICENSE"],
  ["build/three.module.js", "build/three.module.js"],
  ["build/three.core.js", "build/three.core.js"],
  ["examples/jsm/controls/OrbitControls.js", "addons/controls/OrbitControls.js"],
  ["examples/jsm/environments/RoomEnvironment.js", "addons/environments/RoomEnvironment.js"],
  ["examples/jsm/geometries/RoundedBoxGeometry.js", "addons/geometries/RoundedBoxGeometry.js"],
];

// Start clean so files from an old version never linger
rmSync(target, { recursive: true, force: true });

for (const [from, to] of files) {
  const destination = join(target, to);
  mkdirSync(dirname(destination), { recursive: true });
  cpSync(join(source, from), destination);
  console.log(`Copied ${to}`);
}