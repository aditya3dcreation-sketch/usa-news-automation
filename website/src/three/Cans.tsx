"use client";
import { useEffect, useMemo, useRef } from "react";
import { useFrame } from "@react-three/fiber";
import * as THREE from "three";
import { FLAVOURS } from "@/lib/data";
import {
  RIG, VIEW, HERO, RANGE, CAN_WORLD, LABELS, Pose, restPose,
  clamp01, damp, easeOut, easeInOut, lerp,
} from "@/lib/rig";
import { useStore } from "@/lib/store";
import { paintLabel, paintFrost, loadLabelFonts } from "@/lib/labels";
import { getCanGeometry, CAN_H } from "./geometry";

let resolveLabels: () => void = () => {};
export const labelsReady = new Promise<void>((r) => (resolveLabels = r));

const lerpPose = (a: Pose, b: Pose, t: number, out: Pose) => {
  out.x = lerp(a.x, b.x, t);
  out.y = lerp(a.y, b.y, t);
  out.s = lerp(a.s, b.s, t);
  out.rx = lerp(a.rx, b.rx, t);
  out.ry = lerp(a.ry, b.ry, t);
  out.rz = lerp(a.rz, b.rz, t);
  return out;
};
const P = (): Pose => ({ x: 0, y: 0, s: 0, rx: 0, ry: 0, rz: 0 });
const TAU = Math.PI * 2;

export default function Cans() {
  const geo = getCanGeometry();
  const groups = useRef<(THREE.Group | null)[]>([]);
  const frosts = useRef<(THREE.Mesh | null)[]>([]);
  const labelMats = useMemo(
    () =>
      FLAVOURS.map(
        (f) =>
          new THREE.MeshPhysicalMaterial({
            color: f.colors.can,
            metalness: 0.15,
            roughness: 0.28,
            clearcoat: 1,
            clearcoatRoughness: 0.05,
          })
      ),
    []
  );
  const metal = useMemo(
    () => new THREE.MeshStandardMaterial({ color: "#dfe3e8", metalness: 1, roughness: 0.2, side: THREE.DoubleSide }),
    []
  );
  const frostMat = useMemo(
    () =>
      new THREE.MeshPhysicalMaterial({
        transparent: true,
        opacity: 0,
        roughness: 0.12,
        clearcoat: 1,
        depthWrite: false,
        color: "#ffffff",
      }),
    []
  );
  const state = useMemo(
    () => FLAVOURS.map(() => ({ cur: P(), seen: false, hero: P(), story: P(), tgt: P(), card: P() })),
    []
  );

  // paint labels, one per frame, after fonts
  useEffect(() => {
    let cancelled = false;
    (async () => {
      await loadLabelFonts();
      const scale = VIEW.mobile ? 0.62 : 1;
      const order = FLAVOURS.map((_, i) => i);
      for (const i of order) {
        if (cancelled) return;
        await new Promise((r) => requestAnimationFrame(() => r(null)));
        const canvas = paintLabel(FLAVOURS[i], scale);
        LABELS[i] = canvas;
        const tex = new THREE.CanvasTexture(canvas);
        tex.colorSpace = THREE.SRGBColorSpace;
        tex.anisotropy = 8;
        labelMats[i].map = tex;
        labelMats[i].color.set("#ffffff");
        labelMats[i].needsUpdate = true;
      }
      const frost = new THREE.CanvasTexture(paintFrost(VIEW.mobile ? 0.6 : 1));
      frost.colorSpace = THREE.SRGBColorSpace;
      frostMat.map = frost;
      frostMat.needsUpdate = true;
      resolveLabels();
    })();
    return () => {
      cancelled = true;
    };
  }, [labelMats, frostMat]);

  useFrame((s, dtRaw) => {
    const dt = Math.min(dtRaw, 0.05);
    const t = s.clock.elapsedTime;
    const wW = s.viewport.width, wH = s.viewport.height;
    const active = useStore.getState().active;
    const rest = restPose();
    const story = easeInOut(clamp01(RIG.story));
    const intro = easeOut(clamp01(RIG.intro));
    let rankOthers = 0;

    for (let i = 0; i < FLAVOURS.length; i++) {
      const g = groups.current[i];
      if (!g) continue;
      const st = state[i];
      const c = HERO.cans[i];

      // hero slider pose
      const h = st.hero;
      const off = c.off, side = c.side;
      h.x = rest.x + side * off * 0.25;
      h.y = rest.y - off * 1.2 + Math.sin(0.9 * t) * 0.01 - (1 - intro) * 1.0;
      h.s = rest.s;
      h.rx = rest.rx + off * 0.35;
      h.ry = rest.ry + side * off * 1.3 * Math.PI + Math.sin(0.6 * t + i) * 0.25;
      h.rz = rest.rz + side * off * 0.85;

      const isActive = i === active;
      const tgt = lerpPose(h, isActive ? RIG.pose : h, isActive ? story : 0, st.tgt);

      // land into product cards
      let land = 0;
      const box = RANGE.boxes[i];
      if (box && RIG.range > 0) {
        if (isActive) land = easeInOut(RIG.range);
        else {
          land = easeOut(clamp01(RIG.range * 1.6 - 0.3 - 0.08 * rankOthers));
          rankOthers++;
        }
        const cd = st.card;
        const fx = RANGE.fx[i];
        const sy = box.cy - VIEW.y;
        cd.x = (box.cx - VIEW.w / 2) / VIEW.w;
        cd.y = -(sy - VIEW.h / 2) / VIEW.h;
        cd.s = (box.h / VIEW.h) * 0.94;
        cd.rx = 0.04;
        cd.rz = 0;
        cd.ry = Math.round(tgt.ry / TAU) * TAU + fx.spin + Math.sin(t * 0.7 + i) * 0.12;
        if (RANGE.hover === i) {
          cd.y += 0.02;
          cd.rz = Math.sin(t * 2.2) * 0.06;
          cd.ry += Math.sin(t * 2) * 0.25;
        }
        lerpPose(tgt, cd, land, tgt);
      } else if (!isActive) rankOthers++;

      // scroll lean + pointer parallax
      if (isActive) {
        const lean = Math.max(-0.55, Math.min(0.55, RIG.vel * 0.00032)) * (1 - 0.8 * RIG.spot) * (1 - RIG.range);
        tgt.ry += lean;
        tgt.rx += lean * 0.22;
        tgt.rz -= lean * 0.14;
      }
      const par = (1 - 0.7 * story) * (1 - land) * (VIEW.touch ? 0 : 1);
      tgt.x += RIG.px * 0.012 * par;
      tgt.y -= RIG.py * 0.008 * par;
      tgt.ry += RIG.px * 0.25 * par;
      tgt.rx += RIG.py * 0.08 * par;

      const visible = isActive ? true : off < 0.985 || land > 0.002;
      g.visible = visible;
      const cur = st.cur;
      if (!visible) {
        st.seen = false;
        continue;
      }
      if (!st.seen) {
        Object.assign(cur, tgt);
        st.seen = true;
      } else {
        const k = 7;
        cur.x = damp(cur.x, tgt.x, k, dt);
        cur.y = damp(cur.y, tgt.y, k, dt);
        cur.s = damp(cur.s, tgt.s, k, dt);
        cur.rx = damp(cur.rx, tgt.rx, k, dt);
        cur.ry = damp(cur.ry, tgt.ry, k, dt);
        cur.rz = damp(cur.rz, tgt.rz, k, dt);
      }
      const z = (1 - story) * off * 0.8;
      g.position.set(cur.x * wW, cur.y * wH, z);
      g.rotation.set(cur.rx, cur.ry, cur.rz, "ZXY");
      const sc = (cur.s * wH) / CAN_H;
      g.scale.setScalar(sc);

      const fm = frosts.current[i];
      if (fm) fm.visible = isActive && RIG.frost > 0.01;
      if (isActive) {
        CAN_WORLD.x = g.position.x;
        CAN_WORLD.y = g.position.y;
        CAN_WORLD.h = cur.s * wH;
        CAN_WORLD.ry = cur.ry;
      }
    }
    frostMat.opacity = RIG.frost * 0.95;
  }, -2);

  return (
    <>
      {FLAVOURS.map((f, i) => (
        <group key={f.id} ref={(el) => { groups.current[i] = el; }} visible={i === 0}>
          <mesh geometry={geo.label} material={labelMats[i]} />
          <mesh geometry={geo.top} material={metal} />
          <mesh geometry={geo.bottom} material={metal} />
          <mesh geometry={geo.tab} material={metal} />
          <mesh
            ref={(el) => { frosts.current[i] = el; }}
            geometry={geo.frost}
            material={frostMat}
            renderOrder={3}
            visible={false}
          />
        </group>
      ))}
    </>
  );
}
