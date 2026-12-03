/*
  Studio lighting: an environment for reflections, a warm key light with soft
  shadows, a cool rim light, tone mapping, and a floor that only shows shadows.
*/

import * as THREE from "three";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";

export function addLighting(stage) {
  const { renderer, scene } = stage;

  // Tone mapping: squeeze bright highlights into what a screen can show, without washing out
  renderer.toneMapping = THREE.NeutralToneMapping;
  renderer.toneMappingExposure = 1;

  // Shadows. PCFSoftShadowMap was removed in r187; PCFShadowMap plus shadow.radius gives soft edges.
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;

  // Environment: a virtual photo studio for metal and clearcoat to reflect
  const pmrem = new THREE.PMREMGenerator(renderer);
  const room = new RoomEnvironment();
  const environment = pmrem.fromScene(room, 0.04).texture;
  scene.environment = environment;
  scene.environmentIntensity = 0.85;
  room.dispose();
  pmrem.dispose();

  // Key light: warm, high and to the front right. Casts the shadows.
  const key = new THREE.DirectionalLight(0xfff1dd, 1.6);
  key.position.set(4, 9, 5);
  key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048);
  key.shadow.radius = 4;
  key.shadow.bias = -0.0004;
  key.shadow.normalBias = 0.02;
  Object.assign(key.shadow.camera, { left: -4, right: 4, top: 8, bottom: -3, near: 1, far: 25 });
  scene.add(key);

  // Rim light: cool, from behind on the left. Outlines the edges against the dark.
  const rim = new THREE.DirectionalLight(0xcfe0ff, 0.9);
  rim.position.set(-6, 5, -6);
  scene.add(rim);

  // Floor: invisible except where shadows fall on it
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), new THREE.ShadowMaterial({ opacity: 0.32 }));
  floor.rotation.x = -Math.PI / 2;
  floor.receiveShadow = true;
  scene.add(floor);

  // Contact shadow: a soft dark patch right under the object, drawn as a radial gradient
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = 256;
  const context = canvas.getContext("2d");
  const gradient = context.createRadialGradient(128, 128, 10, 128, 128, 128);
  gradient.addColorStop(0, "rgba(0, 0, 0, 0.7)");
  gradient.addColorStop(1, "rgba(0, 0, 0, 0)");
  context.fillStyle = gradient;
  context.fillRect(0, 0, 256, 256);

  const contactShadow = new THREE.Mesh(
    new THREE.PlaneGeometry(4.2, 4.6),
    new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(canvas), transparent: true, depthWrite: false }),
  );
  contactShadow.rotation.x = -Math.PI / 2;
  contactShadow.position.set(0, 0.003, 0.15);
  scene.add(contactShadow);

  return { key, rim, floor, contactShadow, environment };
}