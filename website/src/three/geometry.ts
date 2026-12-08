import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import type { Ingredient } from "@/lib/data";
import { rng } from "@/lib/labels";

/* ------------------------------------------------------------------ */
/* The can: procedural, 330 ml proportions, total height CAN_H         */
/* ------------------------------------------------------------------ */
export const CAN_R = 0.5;
export const WALL_H = 1.42;
export const CAN_H = 1.84;

let canGeo: { label: THREE.BufferGeometry; frost: THREE.BufferGeometry; top: THREE.BufferGeometry; bottom: THREE.BufferGeometry; tab: THREE.BufferGeometry } | null = null;

export function getCanGeometry() {
  if (canGeo) return canGeo;
  // label wall: u = 0.5 faces +Z (camera)
  const label = new THREE.CylinderGeometry(CAN_R, CAN_R, WALL_H, 128, 1, true, Math.PI, Math.PI * 2);
  const frost = new THREE.CylinderGeometry(CAN_R * 1.006, CAN_R * 1.006, WALL_H * 0.98, 96, 1, true, Math.PI, Math.PI * 2);
  const h = WALL_H / 2;
  // shoulder + neck + rim + lid
  const topPts = [
    [CAN_R, h],
    [CAN_R * 0.985, h + 0.06],
    [CAN_R * 0.9, h + 0.16],
    [CAN_R * 0.84, h + 0.22],
    [CAN_R * 0.82, h + 0.25],
    [CAN_R * 0.835, h + 0.27],
    [CAN_R * 0.82, h + 0.285],
    [CAN_R * 0.77, h + 0.275],
    [CAN_R * 0.76, h + 0.24],
    [CAN_R * 0.7, h + 0.235],
    [0.001, h + 0.235],
  ].map(([x, y]) => new THREE.Vector2(x, y));
  const top = new THREE.LatheGeometry(topPts.reverse(), 96);
  const botPts = [
    [CAN_R, -h],
    [CAN_R * 0.97, -h - 0.07],
    [CAN_R * 0.82, -h - 0.15],
    [CAN_R * 0.72, -h - 0.165],
    [CAN_R * 0.66, -h - 0.15],
    [CAN_R * 0.5, -h - 0.11],
    [0.001, -h - 0.09],
  ].map(([x, y]) => new THREE.Vector2(x, y));
  const bottom = new THREE.LatheGeometry(botPts, 96);
  // pull tab
  const tabShape = new THREE.Shape();
  tabShape.absarc(0, 0.05, 0.07, 0, Math.PI * 2, false);
  const hole = new THREE.Path();
  hole.absarc(0, 0.07, 0.035, 0, Math.PI * 2, true);
  tabShape.holes.push(hole);
  const tab = new THREE.ExtrudeGeometry(tabShape, { depth: 0.012, bevelEnabled: false, curveSegments: 20 });
  tab.rotateX(-Math.PI / 2);
  tab.translate(0, h + 0.245, 0.06);
  canGeo = { label, frost, top, bottom, tab };
  return canGeo;
}

/* ------------------------------------------------------------------ */
/* Ingredients: procedural, unit-ish size (~1 across)                  */
/* ------------------------------------------------------------------ */
const bumpify = (g: THREE.BufferGeometry, amt: number, seed: number) => {
  const r = rng(seed);
  const pos = g.attributes.position as THREE.BufferAttribute;
  const map = new Map<string, number>();
  for (let i = 0; i < pos.count; i++) {
    const key = `${pos.getX(i).toFixed(3)},${pos.getY(i).toFixed(3)},${pos.getZ(i).toFixed(3)}`;
    let k = map.get(key);
    if (k === undefined) {
      k = 1 + (r() - 0.5) * amt;
      map.set(key, k);
    }
    pos.setXYZ(i, pos.getX(i) * k, pos.getY(i) * k, pos.getZ(i) * k);
  }
  g.computeVertexNormals();
  return g;
};

const leafGeo = () => {
  const s = new THREE.Shape();
  s.moveTo(0, -0.5);
  s.quadraticCurveTo(0.42, -0.1, 0, 0.5);
  s.quadraticCurveTo(-0.42, -0.1, 0, -0.5);
  const g = new THREE.ExtrudeGeometry(s, { depth: 0.015, bevelEnabled: true, bevelSize: 0.01, bevelThickness: 0.01, bevelSegments: 1, curveSegments: 16 });
  const pos = g.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), y = pos.getY(i);
    pos.setZ(i, pos.getZ(i) + x * x * 0.9 - y * y * 0.2);
  }
  g.computeVertexNormals();
  g.center();
  return g;
};

const petalGeo = () => {
  const s = new THREE.Shape();
  s.moveTo(0, -0.5);
  s.bezierCurveTo(0.55, -0.3, 0.45, 0.45, 0, 0.5);
  s.bezierCurveTo(-0.45, 0.45, -0.55, -0.3, 0, -0.5);
  const g = new THREE.ShapeGeometry(s, 16);
  const pos = g.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), y = pos.getY(i);
    pos.setZ(i, x * x * 1.1 + (y + 0.5) * 0.15);
  }
  g.computeVertexNormals();
  return g;
};

const starGeo = () => {
  const s = new THREE.Shape();
  for (let k = 0; k < 16; k++) {
    const rr = k % 2 ? 0.16 : 0.5;
    const a = (k / 16) * Math.PI * 2;
    const x = Math.cos(a) * rr, y = Math.sin(a) * rr;
    if (k === 0) s.moveTo(x, y);
    else s.lineTo(x, y);
  }
  s.closePath();
  const g = new THREE.ExtrudeGeometry(s, { depth: 0.12, bevelEnabled: true, bevelSize: 0.04, bevelThickness: 0.05, bevelSegments: 2 });
  g.center();
  return g;
};

const chilliGeo = () => {
  const g = new THREE.CapsuleGeometry(0.09, 0.8, 6, 16);
  const pos = g.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < pos.count; i++) {
    const y = pos.getY(i);
    const t = (y + 0.5) / 1;
    const taper = 0.35 + 0.65 * Math.min(1, t * 1.6);
    pos.setX(i, pos.getX(i) * taper + y * y * 0.45);
    pos.setZ(i, pos.getZ(i) * taper);
  }
  g.computeVertexNormals();
  g.center();
  return g;
};

type Spec = { geo: THREE.BufferGeometry; mat: THREE.Material };
const cache = new Map<Ingredient, Spec>();

export function getIngredient(kind: Ingredient): Spec {
  const hit = cache.get(kind);
  if (hit) return hit;
  let geo: THREE.BufferGeometry;
  let mat: THREE.Material;
  const phys = (o: THREE.MeshPhysicalMaterialParameters) => new THREE.MeshPhysicalMaterial(o);
  switch (kind) {
    case "litchi":
      geo = bumpify(new THREE.IcosahedronGeometry(0.5, 12), 0.035, 11);
      mat = phys({ color: "#d63c55", roughness: 0.55, sheen: 0.6, sheenColor: new THREE.Color("#ff9db0"), clearcoat: 0.3 });
      break;
    case "petal":
      geo = petalGeo();
      mat = phys({ color: "#f07aa0", roughness: 0.5, side: THREE.DoubleSide, sheen: 1, sheenColor: new THREE.Color("#ffd1df") });
      break;
    case "leaf":
      geo = leafGeo();
      mat = phys({ color: "#3d9a4c", roughness: 0.35, clearcoat: 0.6, side: THREE.DoubleSide });
      break;
    case "mango":
      geo = new THREE.SphereGeometry(0.5, 40, 28);
      geo.scale(0.78, 1, 0.68);
      mat = phys({ color: "#9fc43e", roughness: 0.32, clearcoat: 0.8, clearcoatRoughness: 0.2 });
      break;
    case "jamun":
      geo = new THREE.SphereGeometry(0.5, 36, 24);
      geo.scale(0.8, 1, 0.8);
      mat = phys({ color: "#2a1240", roughness: 0.18, clearcoat: 1, clearcoatRoughness: 0.05, sheen: 0.4, sheenColor: new THREE.Color("#8a5cf0") });
      break;
    case "salt":
      geo = bumpify(new THREE.OctahedronGeometry(0.5, 0), 0.3, 5);
      mat = phys({ color: "#f6f1ea", roughness: 0.15, transmission: 0.5, thickness: 0.4, flatShading: true });
      break;
    case "blacksalt":
      geo = bumpify(new THREE.OctahedronGeometry(0.5, 0), 0.3, 9);
      mat = phys({ color: "#5e4f63", roughness: 0.3, flatShading: true, clearcoat: 0.6 });
      break;
    case "guava":
      geo = bumpify(new THREE.SphereGeometry(0.5, 36, 26), 0.03, 21);
      mat = phys({ color: "#a9cf58", roughness: 0.55, clearcoat: 0.3 });
      break;
    case "chilli":
      geo = chilliGeo();
      mat = phys({ color: "#d8222a", roughness: 0.15, clearcoat: 1, clearcoatRoughness: 0.05 });
      break;
    case "ginger":
      geo = bumpify(new THREE.IcosahedronGeometry(0.5, 2), 0.25, 33);
      geo.scale(1.3, 0.55, 0.7);
      geo.center();
      mat = phys({ color: "#d4ad72", roughness: 0.85, flatShading: false });
      break;
    case "jaggery":
      geo = new RoundedBoxGeometry(0.8, 0.62, 0.62, 3, 0.12);
      mat = phys({ color: "#7c4013", roughness: 0.75, clearcoat: 0.2 });
      break;
    case "anise":
      geo = starGeo();
      mat = phys({ color: "#5b3420", roughness: 0.7 });
      break;
  }
  const spec = { geo: geo!, mat: mat! };
  cache.set(kind, spec);
  return spec;
}
