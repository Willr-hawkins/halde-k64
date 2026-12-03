/*
  Geometry helpers: the small building blocks the K64 model is made from.
*/

import * as THREE from "three";

/*
  A mesh with shadows switched on, added to a parent at a local position.
  Shadows do nothing until the lights in Sprint 2 task 4 cast them.
*/
export function mesh(geometry, material, parent, x = 0, y = 0, z = 0) {
  const object = new THREE.Mesh(geometry, material);
  object.position.set(x, y, z);
  object.castShadow = true;
  object.receiveShadow = true;
  parent.add(object);
  return object;
}

/*
  A cylinder with rounded (bevelled) top and bottom edges.

  LatheGeometry takes a 2D outline, drawn as points from the centre line
  outwards, and spins it a full turn around the vertical (y) axis.
  The outline here is: centre of the base, out to the edge, round the
  bottom corner, up the side, round the top corner, back to the centre.
*/
export function roundedCyl(radius, height, bevel, segments = 96) {
  const points = [new THREE.Vector2(0, 0)];
  const corner = 6; // points per rounded corner

  // Bottom corner: a quarter circle from pointing down to pointing out
  for (let i = 0; i <= corner; i++) {
    const angle = -Math.PI / 2 + (i / corner) * (Math.PI / 2);
    points.push(new THREE.Vector2(
      radius - bevel + Math.cos(angle) * bevel,
      bevel + Math.sin(angle) * bevel,
    ));
  }

  // Top corner: a quarter circle from pointing out to pointing up
  for (let i = 0; i <= corner; i++) {
    const angle = (i / corner) * (Math.PI / 2);
    points.push(new THREE.Vector2(
      radius - bevel + Math.cos(angle) * bevel,
      height - bevel + Math.sin(angle) * bevel,
    ));
  }

  points.push(new THREE.Vector2(0, height));

  const geometry = new THREE.LatheGeometry(points, segments);
  geometry.translate(0, -height / 2, 0); // centre it on its own middle, like CylinderGeometry
  return geometry;
}

/*
  Places `count` copies of a shape evenly around a circle of `radius`, at height `y`.
  Each copy is turned to face outwards; `twist` adds an extra turn on top (radians).
  All copies share one geometry and one material.
*/
export function ring(parent, count, radius, y, geometry, material, twist = 0) {
  const copies = [];

  for (let i = 0; i < count; i++) {
    const angle = (i / count) * Math.PI * 2;
    const copy = mesh(geometry, material, parent, Math.cos(angle) * radius, y, Math.sin(angle) * radius);
    copy.rotation.y = -angle + twist;
    copies.push(copy);
  }

  return copies;
}

/*
  A part of the grinder: a group with a resting (home) position and an explode offset.
  Everything added to part.group moves with it.
*/
export function part(parent, key, home, offset) {
  const group = new THREE.Group();
  group.name = key;
  group.position.set(...home);
  parent.add(group);

  return {
    key,
    group,
    home: new THREE.Vector3(...home),
    offset: new THREE.Vector3(...offset),
  };
}