/*
  Copies the parts of Three.js we use from node_modules into static/vendor/three/,
  minified, so Django serves them like any other static file.

  Three.js no longer ships minified builds, so each JavaScript file is minified
  here with esbuild (a dev-only tool). Import paths inside the files are kept,
  so three.module.js still finds ./three.core.js.

  Run after changing the three version in package.json:
    npm install
    npm run vendor:three
*/

import { cpSync, mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { transformSync } from "esbuild";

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

  if (to.endsWith(".js")) {
    const code = readFileSync(join(source, from), "utf8");
    const { code: minified } = transformSync(code, { minify: true, format: "esm", target: "es2022", legalComments: "inline" });
    writeFileSync(destination, minified);
    console.log(`Minified ${to}: ${Math.round(code.length / 1024)} KB → ${Math.round(minified.length / 1024)} KB`);
  } else {
    cpSync(join(source, from), destination);
    console.log(`Copied ${to}`);
  }
}