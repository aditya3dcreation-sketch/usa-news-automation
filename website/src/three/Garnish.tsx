"use client";
import { useMemo, useRef } from "react";
import { useFrame } from "@react-three/fiber";
import * as THREE from "three";
import { FLAVOURS, Breath } from "@/lib/data";
import { RIG, VIEW, HERO, restPose, clamp01, easeOut, easeOutBack, lerp } from "@/lib/rig";
import { useStore } from "@/lib/store";
import { rng } from "@/lib/labels";
import { getIngredient } from "./geometry";

type Slot = { k: number; o: [number, number, number]; s: number; face?: boolean };
const SLOTS: Slot[] = [
  { k: 0, o: [0.64, -0.3, 0.5], s: 0.36, face: true },
  { k: 0, o: [-0.68, 0.36, -0.4], s: 0.27 },
  { k: 1, o: [-0.6, -0.36, 0.45], s: 0.17 },
  { k: 1, o: [0.62, 0.44, -0.2], s: 0.15 },
  { k: 2, o: [0.98, 0.1, -0.7], s: 0.17 },
  { k: 1, o: [-1.0, -0.02, -0.9], s: 0.13 },
  { k: 2, o: [-0.36, 0.7, -0.6], s: 0.15 },
];

const BREATH_COLOR: Record<Breath, string> = {
  petals: "#ff8fb1",
  sun: "#ffe066",
  rain: "#9fd3ff",
  fire: "#ff7a2e",
  snow: "#ffffff",
};

function spriteTex() {
  const c = document.createElement("canvas");
  c.width = c.height = 64;
  const ctx = c.getContext("2d")!;
  const g = ctx.createRadialGradient(32, 32, 0, 32, 32, 32);
  g.addColorStop(0, "rgba(255,255,255,1)");
  g.addColorStop(0.35, "rgba(255,255,255,0.8)");
  g.addColorStop(1, "rgba(255,255,255,0)");
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 64, 64);
  const t = new THREE.CanvasTexture(c);
  return t;
}

const BREATH_N = 48;

export default function Garnish() {
  const kits = useRef<(THREE.Group | null)[]>([]);
  const pieces = useRef<(THREE.Mesh | null)[][]>(FLAVOURS.map(() => []));
  const faces = useRef<(THREE.Group | null)[]>([]);
  const breathPts = useRef<THREE.Points>(null);

  const params = useMemo(
    () =>
      FLAVOURS.map((_, fi) => {
        const r = rng(fi * 1000 + 3);
        return SLOTS.map((s, si) => ({
          rot: new THREE.Euler(r() * 6, r() * 6, r() * 6),
          spin: new THREE.Vector3((r() - 0.5) * 0.6, (r() - 0.5) * 0.8, (r() - 0.5) * 0.4),
          phase: r() * 6,
          start: 1.6 + r() * 0.7,
          delay: si * 0.06,
        }));
      }),
    []
  );

  const faceMats = useMemo(
    () => ({
      white: new THREE.MeshBasicMaterial({ color: "#ffffff" }),
      ink: new THREE.MeshBasicMaterial({ color: "#16120e" }),
      tongue: new THREE.MeshBasicMaterial({ color: "#ff6f8f" }),
      cheek: new THREE.MeshBasicMaterial({ color: "#ff6f8f", transparent: true, opacity: 0.55 }),
    }),
    []
  );
  const faceGeo = useMemo(
    () => ({
      eye: new THREE.CircleGeometry(0.12, 32),
      rim: new THREE.CircleGeometry(0.14, 32),
      pupil: new THREE.CircleGeometry(0.06, 24),
      glint: new THREE.CircleGeometry(0.02, 12),
      smile: new THREE.TorusGeometry(0.12, 0.024, 8, 32, Math.PI),
      o: new THREE.CircleGeometry(0.07, 24),
      cheek: new THREE.CircleGeometry(0.065, 24),
      brow: new THREE.CapsuleGeometry(0.018, 0.1, 4, 8),
    }),
    []
  );

  const breath = useMemo(() => {
    const pos = new Float32Array(BREATH_N * 3);
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    const mat = new THREE.PointsMaterial({
      size: 0.16,
      map: typeof document !== "undefined" ? spriteTex() : null,
      transparent: true,
      depthWrite: false,
      depthTest: false,
      opacity: 0,
      blending: THREE.AdditiveBlending,
    });
    const vel = new Float32Array(BREATH_N * 3);
    const life = new Float32Array(BREATH_N);
    return { geo, mat, vel, life, t0: -10, next: FLAVOURS.map(() => 0), lastMode: FLAVOURS.map(() => "") };
  }, []);

  const blink = useRef({ next: 2, until: 0, gaspUntil: 0, nextGasp: 7 });

  useFrame((s, dtRaw) => {
    const dt = Math.min(dtRaw, 0.05);
    const now = s.clock.elapsedTime;
    const perf = performance.now() / 1000;
    const wW = s.viewport.width, wH = s.viewport.height;
    const rest = restPose();
    const intro = easeOut(clamp01(RIG.intro));
    const story = clamp01(RIG.story);
    const canH = rest.s * wH;
    const ax = rest.x * wW, ay = (rest.y - (1 - intro)) * wH;
    const spread = 1 + 1.4 * story;
    const fade = 1 - story;
    const mobile = VIEW.mobile;
    const active = useStore.getState().active;
    const B = blink.current;
    if (now > B.next) {
      B.until = now + 0.16;
      B.next = now + 2.2 + Math.random() * 2.6;
    }
    if (now > B.nextGasp) {
      B.gaspUntil = now + 0.5;
      B.nextGasp = now + 7.2;
    }
    const blinking = now < B.until;

    for (let fi = 0; fi < FLAVOURS.length; fi++) {
      const kit = kits.current[fi];
      if (!kit) continue;
      const g = HERO.garnish[fi];
      if (g.mode === "leaving" && perf - g.t0 > 1.4) g.mode = "out";
      if (g.mode === "arriving" && perf - g.t0 > 2.2) g.mode = "in";
      const show = g.mode !== "out" && story < 0.97;
      kit.visible = show;
      if (!show) continue;
      const P = params[fi];
      let facePos: THREE.Vector3 | null = null;
      let faceScale = 0;
      SLOTS.forEach((slot, si) => {
        const m = pieces.current[fi][si];
        if (!m) return;
        if (mobile && si >= 5) {
          m.visible = false;
          return;
        }
        m.visible = true;
        const pp = P[si];
        const mk = mobile ? 0.82 : 1;
        let x = slot.o[0] * mk * canH * spread;
        let y = slot.o[1] * canH * spread;
        const z = slot.o[2] * canH;
        let sc = slot.s * canH * (mobile ? 0.9 : 1);
        let spinExtra = 0;
        if (g.mode === "arriving" || g.mode === "in") {
          const age = perf - g.t0;
          const p = g.mode === "in" ? 1 : clamp01((age - 0.25 - pp.delay * 0.8) / 1.0);
          sc *= easeOutBack(p);
          x += g.side * lerp(pp.start, 0, easeOut(p)) * canH;
          spinExtra = 4 * (1 - p);
        } else if (g.mode === "leaving") {
          const q = clamp01((perf - g.t0) / 0.75);
          const q2 = q * q;
          x += g.side * 2.5 * q2 * canH;
          y += 1.2 * q2 * canH;
          spinExtra = q * 6;
          sc *= 1 - 0.6 * q;
        }
        y += Math.sin(now * 1.1 + pp.phase) * 0.018 * canH;
        const par = VIEW.touch ? 0 : 1;
        x += RIG.px * 0.06 * (slot.o[2] + 1) * par;
        y -= RIG.py * 0.04 * (slot.o[2] + 1) * par;
        m.position.set(ax + x, ay + y, z);
        m.rotation.set(
          pp.rot.x + now * pp.spin.x + spinExtra,
          pp.rot.y + now * pp.spin.y + spinExtra * 0.6,
          pp.rot.z + now * pp.spin.z
        );
        m.scale.setScalar(Math.max(0.0001, sc * fade));
        if (slot.face) {
          facePos = m.position;
          faceScale = sc * fade;
          m.rotation.set(0.1, now * 0.3 + pp.phase, Math.sin(now * 0.8) * 0.1);
        }
      });

      // face
      const face = faces.current[fi];
      if (face) {
        face.visible = !!facePos && faceScale > 0.001;
        if (facePos) {
          const fp = facePos as THREE.Vector3;
          face.position.set(fp.x, fp.y, fp.z + faceScale * 0.52);
          face.scale.setScalar(faceScale);
          const eyes = face.getObjectByName("eyes");
          if (eyes) eyes.scale.y = blinking ? 0.1 : 1;
          ["pupilL", "pupilR"].forEach((n) => {
            const pu = face.getObjectByName(n);
            if (pu) {
              pu.position.x = (n === "pupilL" ? -0.16 : 0.16) + RIG.px * 0.045;
              pu.position.y = -RIG.py * 0.04;
            }
          });
          // breathing
          if (fi === active && g.mode !== "leaving") {
            if (breath.lastMode[fi] !== g.mode && (g.mode === "arriving" || g.mode === "in")) {
              if (g.mode === "arriving") breath.next[fi] = now + 2.6;
            }
            breath.lastMode[fi] = g.mode;
            if (breath.next[fi] === 0) breath.next[fi] = now + 2.6;
            if (now > breath.next[fi] && story < 0.05) {
              breath.next[fi] = now + 9;
              breath.t0 = now;
              breath.mat.color.set(BREATH_COLOR[FLAVOURS[fi].breath]);
              const pos = breath.geo.attributes.position as THREE.BufferAttribute;
              for (let k = 0; k < BREATH_N; k++) {
                pos.setXYZ(k, fp.x - faceScale * 0.1, fp.y - faceScale * 0.12, fp.z + faceScale * 0.6);
                const sp = (1.2 + Math.random() * 1.4) * canH;
                breath.vel[k * 3] = -sp;
                breath.vel[k * 3 + 1] = (Math.random() - 0.3) * 0.6 * canH;
                breath.vel[k * 3 + 2] = (Math.random() - 0.5) * 0.3 * canH;
                breath.life[k] = Math.random() * 0.5;
              }
              pos.needsUpdate = true;
            }
          }
          const bt = now - breath.t0;
          const breathing = fi === active && bt < 1.6;
          const o = face.getObjectByName("o");
          const smile = face.getObjectByName("smile");
          const gasp = now < B.gaspUntil;
          if (o && smile) {
            o.visible = breathing || gasp;
            smile.visible = !o.visible;
          }
          ["cheekL", "cheekR"].forEach((n) => {
            const ch = face.getObjectByName(n);
            if (ch) ch.scale.setScalar(breathing ? 1.5 : 1);
          });
        }
      }
    }

    // breath particles
    const bt = now - breath.t0;
    const pts = breathPts.current;
    if (pts) {
      pts.visible = bt < 1.8 && story < 0.3;
      if (pts.visible) {
        const pos = breath.geo.attributes.position as THREE.BufferAttribute;
        for (let k = 0; k < BREATH_N; k++) {
          if (bt < breath.life[k]) continue;
          pos.setXYZ(
            k,
            pos.getX(k) + breath.vel[k * 3] * dt,
            pos.getY(k) + breath.vel[k * 3 + 1] * dt + Math.sin(now * 8 + k) * 0.002,
            pos.getZ(k) + breath.vel[k * 3 + 2] * dt
          );
        }
        pos.needsUpdate = true;
        breath.mat.size = 0.12 * canH * (1 + bt);
        breath.mat.opacity = Math.max(0, 1 - bt / 1.6) * 0.9 * (1 - story);
      }
    }
  });

  return (
    <>
      {FLAVOURS.map((f, fi) => (
        <group key={f.id} ref={(el) => { kits.current[fi] = el; }} visible={false}>
          {SLOTS.map((slot, si) => {
            const spec = getIngredient(f.ingredients[slot.k]);
            return (
              <mesh
                key={si}
                ref={(el) => { pieces.current[fi][si] = el; }}
                geometry={spec.geo}
                material={spec.mat}
              />
            );
          })}
          <group ref={(el) => { faces.current[fi] = el; }}>
            <group name="eyes" position={[0, 0.08, 0]}>
              <mesh geometry={faceGeo.rim} material={faceMats.ink} position={[-0.16, 0, -0.002]} />
              <mesh geometry={faceGeo.rim} material={faceMats.ink} position={[0.16, 0, -0.002]} />
              <mesh geometry={faceGeo.eye} material={faceMats.white} position={[-0.16, 0, 0]} />
              <mesh geometry={faceGeo.eye} material={faceMats.white} position={[0.16, 0, 0]} />
              <mesh name="pupilL" geometry={faceGeo.pupil} material={faceMats.ink} position={[-0.16, 0, 0.002]} />
              <mesh name="pupilR" geometry={faceGeo.pupil} material={faceMats.ink} position={[0.16, 0, 0.002]} />
            </group>
            <mesh geometry={faceGeo.brow} material={faceMats.ink} position={[-0.17, 0.27, 0]} rotation={[0, 0, 1.8]} />
            <mesh geometry={faceGeo.brow} material={faceMats.ink} position={[0.17, 0.27, 0]} rotation={[0, 0, -1.8]} />
            <mesh name="smile" geometry={faceGeo.smile} material={faceMats.ink} position={[0, -0.08, 0]} rotation={[0, 0, Math.PI]} />
            <mesh name="o" geometry={faceGeo.o} material={faceMats.ink} position={[0, -0.14, 0]} visible={false} />
            <mesh name="cheekL" geometry={faceGeo.cheek} material={faceMats.cheek} position={[-0.3, -0.06, 0]} />
            <mesh name="cheekR" geometry={faceGeo.cheek} material={faceMats.cheek} position={[0.3, -0.06, 0]} />
          </group>
        </group>
      ))}
      <points ref={breathPts} geometry={breath.geo} material={breath.mat} renderOrder={30} frustumCulled={false} visible={false} />
    </>
  );
}
