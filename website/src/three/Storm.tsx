"use client";
import { useMemo, useRef } from "react";
import { useFrame } from "@react-three/fiber";
import * as THREE from "three";
import { FLAVOURS } from "@/lib/data";
import { RIG, VIEW, CAN_WORLD, STORM, clamp01, damp, easeOutBack } from "@/lib/rig";
import { useStore } from "@/lib/store";
import { rng } from "@/lib/labels";
import { getIngredient } from "./geometry";

type Inst = { orbit: boolean; a0: number; r: number; h: number; spd: number; v: number; delay: number; y0: number; rise: number; rot: THREE.Euler; spin: THREE.Vector3 };

const ORBIT = 2;
const STORMN = 5;

export default function Storm() {
  const meshes = useRef<(THREE.InstancedMesh | null)[][]>(FLAVOURS.map(() => []));
  const dummy = useMemo(() => new THREE.Object3D(), []);
  const phase = useRef(0);
  const data = useMemo(
    () =>
      FLAVOURS.map((_, fi) =>
        [0, 1, 2].map((k) => {
          const r = rng(fi * 77 + k * 13 + 1);
          const list: Inst[] = [];
          for (let j = 0; j < ORBIT + STORMN; j++) {
            const orbit = j < ORBIT;
            list.push({
              orbit,
              a0: r() * Math.PI * 2,
              r: orbit ? 0.48 + r() * 0.42 : r(),
              h: (r() - 0.5) * (orbit ? 0.8 : 2),
              spd: 0.6 + r() * 0.8,
              v: 0.7 + r() * 0.6,
              delay: r() * 0.4,
              y0: r() * 2 - 1,
              rise: 0.15 + r() * 0.25,
              rot: new THREE.Euler(r() * 6, r() * 6, r() * 6),
              spin: new THREE.Vector3((r() - 0.5) * 2, (r() - 0.5) * 2, (r() - 0.5) * 2),
            });
          }
          return list;
        })
      ),
    []
  );

  useFrame((s, dtRaw) => {
    const dt = Math.min(dtRaw, 0.05);
    const target = 1 + Math.min(2.6, Math.abs(RIG.vel) / 650);
    STORM.wind = damp(STORM.wind, target, target > STORM.wind ? 5 : 1.4, dt);
    phase.current += STORM.wind * dt;
    const on = RIG.burst > 0.005;
    const active = useStore.getState().active;
    const t = s.clock.elapsedTime;
    const wW = s.viewport.width, wH = s.viewport.height;
    const canH = CAN_WORLD.h;
    const mobile = VIEW.mobile;

    for (let fi = 0; fi < FLAVOURS.length; fi++) {
      for (let k = 0; k < 3; k++) {
        const m = meshes.current[fi][k];
        if (!m) continue;
        const vis = on && fi === active;
        m.visible = vis;
        if (!vis) continue;
        const list = data[fi][k];
        list.forEach((p, j) => {
          let x: number, y: number, z: number, sc: number;
          const hide = mobile && (j === 1 || j > 4);
          if (p.orbit) {
            const appear = easeOutBack(clamp01(RIG.burst * 1.5 - p.delay));
            const ang = p.a0 + RIG.orbit * p.spd * 1.4 * Math.PI + phase.current * 0.6 + k * 2.1;
            const rad = p.r * canH * (0.3 + 0.7 * appear);
            x = CAN_WORLD.x + Math.cos(ang) * rad;
            y = CAN_WORLD.y + p.h * canH * 0.5;
            z = Math.sin(ang) * rad;
            sc = 0.16 * canH * p.v * Math.max(0, appear);
          } else {
            const appear = clamp01(RIG.burst * 1.4 - p.delay);
            const ang = p.a0 + phase.current * 0.35 * p.spd;
            const rad = canH * 0.6 + (wW / 2) * 1.05 * p.r;
            x = CAN_WORLD.x * 0.4 + Math.cos(ang) * rad;
            z = Math.max(-4.2, Math.min(4.2, Math.sin(ang) * rad * 0.5));
            const span = 2.3;
            let u = p.y0 + phase.current * p.rise;
            u = ((((u + span / 2) % span) + span) % span) - span / 2;
            y = u * (wH / 2) * 1.1;
            const edge = 1 - Math.pow(Math.abs(u) / (span / 2), 6);
            sc = 0.14 * canH * p.v * appear * edge * (mobile ? 0.8 : 1);
          }
          if (hide) sc = 0;
          dummy.position.set(x, y, z);
          dummy.rotation.set(p.rot.x + t * p.spin.x, p.rot.y + t * p.spin.y, p.rot.z + t * p.spin.z);
          dummy.scale.setScalar(Math.max(0.0001, sc));
          dummy.updateMatrix();
          m.setMatrixAt(j, dummy.matrix);
        });
        m.instanceMatrix.needsUpdate = true;
      }
    }
  });

  return (
    <>
      {FLAVOURS.map((f, fi) =>
        f.ingredients.map((kind, k) => {
          const spec = getIngredient(kind);
          return (
            <instancedMesh
              key={f.id + k}
              ref={(el) => { meshes.current[fi][k] = el; }}
              args={[spec.geo, spec.mat, ORBIT + STORMN]}
              frustumCulled={false}
              visible={false}
            />
          );
        })
      )}
    </>
  );
}
