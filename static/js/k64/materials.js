/*
  Materials for the K64, plus textures drawn on canvases in code.

  The body material is the only one that changes: setFinish() applies a
  finish's colour and material values, which come from the Finish model.
*/

import * as THREE from "three";

import { FOLLOW } from "./motion.js";

/*
  A greyscale texture drawn pixel by pixel. paint(x, y) returns 0 (black) to 1 (white).
  Used as bump and roughness maps, which read brightness as height or roughness.
*/
export function canvasTex(size, paint, repeat = 1) {
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = size;
  const context = canvas.getContext("2d");
  const image = context.createImageData(size, size);

  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      const value = paint(x, y) * 255;
      const i = (y * size + x) * 4;
      image.data[i] = image.data[i + 1] = image.data[i + 2] = value;
      image.data[i + 3] = 255;
    }
  }

  context.putImageData(image, 0, 0);

  const texture = new THREE.CanvasTexture(canvas);
  texture.wrapS = texture.wrapT = THREE.RepeatWrapping;
  texture.repeat.set(repeat, repeat);
  return texture;
}

export function createMaterials() {
  // Fine random speckle: the texture of powder coat and rubber
  const grain = canvasTex(256, () => 0.5 + Math.random() * 0.5, 6);

  // Horizontal streaks: every row gets one random brightness, like brushed metal
  const rows = Array.from({ length: 512 }, () => Math.random());
  const brushedStreaks = canvasTex(512, (x, y) => 0.72 + rows[y] * 0.2 + Math.random() * 0.08);

  return {
    // Powder-coated body. Colour, metalness, roughness and clearcoat come from the finish.
    body: new THREE.MeshPhysicalMaterial({ clearcoatRoughness: 0.35, bumpMap: grain, bumpScale: 0.12 }),
    steel: new THREE.MeshStandardMaterial({ color: 0xd4d1ca, metalness: 1, roughness: 0.3, roughnessMap: brushedStreaks }),
    brushed: new THREE.MeshStandardMaterial({ color: 0xa8a49c, metalness: 1, roughness: 0.48, roughnessMap: brushedStreaks }),
    rubber: new THREE.MeshStandardMaterial({ color: 0x1d1d21, roughness: 0.9, bumpMap: grain, bumpScale: 0.2 }),
    black: new THREE.MeshStandardMaterial({ color: 0x18181a, metalness: 0.35, roughness: 0.42 }),
    opening: new THREE.MeshStandardMaterial({ color: 0x050505, roughness: 1 }),
    amber: new THREE.MeshStandardMaterial({ color: 0xd9a55b, emissive: 0xd9a55b, emissiveIntensity: 0.7 }),
    logo: new THREE.MeshStandardMaterial({ transparent: true, metalness: 0.7, roughness: 0.3 }),
  };
}

/*
  Apply a finish from the database, e.g.
  { body_colour: "#3A3B3E", logo_colour: "#C9C6C0", metalness: 0.5, roughness: 0.42, clearcoat: 0.35 }
*/
export function setFinish(materials, finish) {
  materials.body.color.set(finish.body_colour);
  materials.body.metalness = finish.metalness;
  materials.body.roughness = finish.roughness;
  materials.body.clearcoat = finish.clearcoat;
  materials.logo.color.set(finish.logo_colour);
}

function setFinishValues(materials, values) {
  materials.body.color.copy(values.body);
  materials.logo.color.copy(values.logo);
  materials.body.metalness = values.metalness;
  materials.body.roughness = values.roughness;
  materials.body.clearcoat = values.clearcoat;
}

/*
  Eases the body and logo from one finish to the next instead of snapping.
  Call set(finish) when a swatch is picked and update(delta) every frame.
*/
export function createFinishTransition(materials, { speed = FOLLOW } = {}) {
  const target = {
    body: new THREE.Color(),
    logo: new THREE.Color(),
    metalness: 0,
    roughness: 0,
    clearcoat: 0,
  };
  let moving = false;

  function set(finish, { instant = false } = {}) {
    target.body.set(finish.body_colour);
    target.logo.set(finish.logo_colour);
    target.metalness = finish.metalness;
    target.roughness = finish.roughness;
    target.clearcoat = finish.clearcoat;

    if (instant) {
      setFinish(materials, finish);
      moving = false;
    } else {
      moving = true;
    }
  }

  function update(delta) {
    if (!moving) return;

    const t = 1 - Math.exp(-speed * delta); // same feel at any frame rate
    const body = materials.body;
    body.color.lerp(target.body, t);
    materials.logo.color.lerp(target.logo, t);
    body.metalness += (target.metalness - body.metalness) * t;
    body.roughness += (target.roughness - body.roughness) * t;
    body.clearcoat += (target.clearcoat - body.clearcoat) * t;

    // Snap and stop once the difference is too small to see
    const remaining =
      Math.abs(body.color.r - target.body.r) +
      Math.abs(body.color.g - target.body.g) +
      Math.abs(body.color.b - target.body.b) +
      Math.abs(body.metalness - target.metalness) +
      Math.abs(body.roughness - target.roughness) +
      Math.abs(body.clearcoat - target.clearcoat);

    if (remaining < 0.003) {
      setFinishValues(materials, target);
      moving = false;
    }
  }

  return { set, update };
}