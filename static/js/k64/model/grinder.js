/*
  The Halde K64, built entirely in code.

  createGrinder(data) takes the finishes and parts from Django (via json_script)
  and returns { group, parts, setFinish, setExplode }.
  Resting positions and shapes live here; finish values and explode offsets come
  from the database.
*/

import * as THREE from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";

import { mesh, part, ring, roundedCyl } from "../geometry.js";
import { createMaterials, setFinish as applyFinish } from "../materials.js";

// Where each part sits when the grinder is assembled (scene units)
const HOME = {
  body: [0, 0, 0],
  cup: [0, 0.3, 0.95],
  lower_burr: [0, 2.96, -0.25],
  collar: [0, 3.06, -0.25],
  upper_burr: [0, 3.14, -0.25],
  bellows: [0, 3.24, -0.25],
  lid: [0, 3.91, -0.25],
};


// Where each part's callout pin points; [distance to the side, height], relative to the part
export const ANCHORS = {
  lid: [0.75, 0],
  bellows: [0.68, 0.3],
  collar: [0.9, 0],
  upper_burr: [0.65, 0],
  lower_burr: [0.65, 0],
  body: [0.78, 1.2],
  cup: [0.42, 0.3],
};


export function createGrinder(data) {
  const materials = createMaterials();
  const group = new THREE.Group();
  const offsets = Object.fromEntries(data.parts.map((p) => [p.key, p.explode_offset]));
  const parts = {};

  function addPart(key) {
    parts[key] = part(group, key, HOME[key], offsets[key] ?? [0, 0, 0]);
    return parts[key].group;
  }

  buildBody(addPart("body"), materials);
  buildCup(addPart("cup"), materials);
  buildBurr(addPart("lower_burr"), materials, true);
  buildBurr(addPart("upper_burr"), materials, false);
  buildCollar(addPart("collar"), materials);
  buildBellows(addPart("bellows"), materials);
  buildLid(addPart("lid"), materials);

  // Apply a finish by slug; returns the finish so the page can show its name
  function setFinish(slug) {
    const finish = data.finishes.find((f) => f.slug === slug);
    if (finish) applyFinish(materials, finish);
    return finish;
  }

  // 0 = assembled, 1 = fully exploded
  function setExplode(amount) {
    for (const p of Object.values(parts)) {
      p.group.position.copy(p.home).addScaledVector(p.offset, amount);
    }
  }

  const defaultFinish = data.finishes.find((f) => f.is_default) ?? data.finishes[0];
  if (defaultFinish) setFinish(defaultFinish.slug);

  return { group, parts, materials, setFinish, setExplode, defaultFinish };
}

// Body, base, feet, spout, switch, cable and logo
function buildBody(body, m) {
  for (const [x, z] of [[-0.9, -0.85], [0.9, -0.85], [-0.9, 1.35], [0.9, 1.35]]) {
    mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.04, 24), m.rubber, body, x, 0.02, z);
  }
  mesh(new RoundedBoxGeometry(2.2, 0.26, 2.5, 6, 0.1), m.body, body, 0, 0.17, 0.25);
  mesh(new RoundedBoxGeometry(1.5, 2.56, 1.5, 8, 0.2), m.body, body, 0, 1.6, -0.25);

  // Spout and its opening
  mesh(new RoundedBoxGeometry(0.36, 0.34, 0.5, 4, 0.08), m.black, body, 0, 1.74, 0.7);
  mesh(new RoundedBoxGeometry(0.2, 0.08, 0.06, 2, 0.02), m.opening, body, 0, 1.6, 0.93);

  // Power switch on the side
  mesh(new RoundedBoxGeometry(0.05, 0.34, 0.2, 3, 0.02), m.black, body, 0.76, 0.75, -0.25);
  const toggle = mesh(new RoundedBoxGeometry(0.07, 0.12, 0.09, 3, 0.02), m.black, body, 0.8, 0.8, -0.25);
  toggle.rotation.z = -0.25;

  // Brass indicator dot
  const dot = mesh(new THREE.CylinderGeometry(0.04, 0.04, 0.02, 24), m.amber, body, 0, 2.6, 0.51);
  dot.rotation.x = Math.PI / 2;

  // Cable out of the back
  const cablePath = new THREE.CatmullRomCurve3(
    [[0, 0.6, -0.98], [0, 0.5, -1.25], [0.2, 0.12, -1.6], [0.7, 0.04, -2.1], [1.5, 0.04, -2.6]].map((p) => new THREE.Vector3(...p)),
  );
  mesh(new THREE.TubeGeometry(cablePath, 64, 0.035, 12, false), m.rubber, body);
  mesh(new THREE.CylinderGeometry(0.07, 0.07, 0.08, 24), m.black, body, 0, 0.6, -1.0).rotation.x = Math.PI / 2;

  // HALDE logo, drawn on a canvas in Archivo
  const logo = new THREE.Mesh(new THREE.PlaneGeometry(0.62, 0.155), m.logo);
  logo.position.set(0, 2.2, 0.502);
  body.add(logo);
  drawLogo(m.logo);
  document.fonts?.ready.then(() => drawLogo(m.logo));
}

function drawLogo(material) {
  const canvas = document.createElement("canvas");
  canvas.width = 512;
  canvas.height = 128;
  const context = canvas.getContext("2d");
  context.fillStyle = "#ffffff";
  context.font = "800 92px Archivo, sans-serif";
  context.textAlign = "center";
  context.textBaseline = "middle";
  if ("letterSpacing" in context) context.letterSpacing = "10px";
  context.fillText("HALDE", 256, 68);

  material.map?.dispose();
  material.map = new THREE.CanvasTexture(canvas);
  material.map.colorSpace = THREE.SRGBColorSpace;
  material.needsUpdate = true;
}

// Dosing cup: a lathe outline with real wall thickness and a rolled lip
function buildCup(cup, m) {
  const profile = [
    [0, 0], [0.33, 0], [0.37, 0.03], [0.39, 0.5], [0.41, 0.53],
    [0.4, 0.56], [0.37, 0.55], [0.355, 0.08], [0.33, 0.06], [0, 0.06],
  ].map(([x, y]) => new THREE.Vector2(x, y));
  mesh(new THREE.LatheGeometry(profile, 96), m.brushed, cup);
}

// Burr: steel disc, outer cutting teeth, inner breaker teeth and fixing screws
function buildBurr(burr, m, facingUp) {
  const side = facingUp ? 1 : -1;
  mesh(roundedCyl(0.62, 0.1, 0.02), m.steel, burr);
  mesh(new THREE.CylinderGeometry(0.15, 0.15, 0.12, 32), m.opening, burr);
  ring(burr, 64, 0.5, side * 0.065, new THREE.BoxGeometry(0.17, 0.035, 0.022), m.steel, 0.6);
  ring(burr, 8, 0.27, side * 0.075, new THREE.BoxGeometry(0.2, 0.055, 0.06), m.steel, 1.0);
  ring(burr, 3, 0.4, side * -0.052, new THREE.CylinderGeometry(0.035, 0.035, 0.012, 16), m.black);
}

// Adjustment collar: bevelled ring, knurled grip, scale marks and the brass marker
function buildCollar(collar, m) {
  mesh(roundedCyl(0.86, 0.36, 0.05), m.brushed, collar);
  ring(collar, 150, 0.862, -0.02, new THREE.BoxGeometry(0.016, 0.2, 0.018), m.brushed);
  ring(collar, 48, 0.74, 0.181, new THREE.BoxGeometry(0.07, 0.004, 0.01), m.black);
  mesh(new THREE.BoxGeometry(0.03, 0.006, 0.16), m.amber, collar, 0, 0.182, 0.74);
}

// Bellows: rubber core with stacked rings
function buildBellows(bellows, m) {
  mesh(new THREE.CylinderGeometry(0.55, 0.58, 0.6, 64), m.rubber, bellows, 0, 0.3, 0);
  for (const y of [0.08, 0.22, 0.36, 0.5]) {
    mesh(new THREE.TorusGeometry(0.58, 0.065, 20, 96), m.rubber, bellows, 0, y, 0).rotation.x = Math.PI / 2;
  }
}

// Lid: bevelled cap with an inset disc in the body colour
function buildLid(lid, m) {
  mesh(roundedCyl(0.72, 0.16, 0.05), m.black, lid);
  mesh(roundedCyl(0.32, 0.04, 0.012), m.body, lid, 0, 0.085, 0);
}