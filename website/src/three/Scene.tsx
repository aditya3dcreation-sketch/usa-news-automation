"use client";
import { useEffect, useRef, useState } from "react";
import { Canvas, useFrame, useThree } from "@react-three/fiber";
import { Environment, Lightformer, PerformanceMonitor } from "@react-three/drei";
import * as THREE from "three";
import gsap from "gsap";
import { RIG, VIEW, RANGE } from "@/lib/rig";
import { useStore } from "@/lib/store";
import Cans, { labelsReady } from "./Cans";
import Garnish from "./Garnish";
import Storm from "./Storm";
import Tide from "./Tide";

function Lights() {
  const amb = useRef<THREE.AmbientLight>(null);
  const key = useRef<THREE.DirectionalLight>(null);
  const fill = useRef<THREE.DirectionalLight>(null);
  const rimL = useRef<THREE.PointLight>(null);
  const rimR = useRef<THREE.PointLight>(null);
  const spot = useRef<THREE.SpotLight>(null);
  const scene = useThree((s) => s.scene);
  useFrame(() => {
    const s = RIG.spot;
    if (amb.current) amb.current.intensity = 0.5 * (1 - 0.85 * s);
    if (key.current) key.current.intensity = 1.6 * (1 - 0.85 * s);
    if (fill.current) fill.current.intensity = 0.95 * (1 - 0.9 * s);
    if (rimL.current) rimL.current.intensity = 28 * s;
    if (rimR.current) rimR.current.intensity = 18 * s;
    if (spot.current) {
      spot.current.intensity = 260 * s;
      spot.current.visible = s > 0.01;
    }
    scene.environmentIntensity = 1 - 0.78 * s;
  });
  return (
    <>
      <ambientLight ref={amb} intensity={0.5} />
      <directionalLight ref={key} position={[4, 6, 6]} intensity={1.6} color="#fff1dc" />
      <directionalLight ref={fill} position={[-6, 2, 3]} intensity={0.95} color="#dce8ff" />
      <pointLight ref={rimL} position={[-2.5, 1, -2]} intensity={0} color="#ff8a3d" distance={12} />
      <pointLight ref={rimR} position={[3.5, -1, -2]} intensity={0} color="#ffb067" distance={12} />
      <spotLight ref={spot} position={[-2, 1.5, 7]} angle={0.32} penumbra={0.9} intensity={0} color="#ffd9a8" visible={false} />
    </>
  );
}

function Studio() {
  return (
    <Environment resolution={256} frames={1}>
      <Lightformer form="rect" intensity={2.2} position={[0, 6, 2]} rotation-x={Math.PI / 2} scale={[8, 4, 1]} />
      <Lightformer form="rect" intensity={1.6} position={[-6, 1, 1]} rotation-y={Math.PI / 2} scale={[2, 9, 1]} />
      <Lightformer form="rect" intensity={1.6} position={[6, 1, 1]} rotation-y={-Math.PI / 2} scale={[2, 9, 1]} />
      <Lightformer form="rect" intensity={0.9} color="#ffd9b0" position={[0, 0, 8]} scale={[10, 4, 1]} />
      <Lightformer form="rect" intensity={0.6} color="#ffcf9e" position={[0, -5, 2]} rotation-x={-Math.PI / 2} scale={[10, 6, 1]} />
      <Lightformer form="ring" intensity={1.2} position={[3, 3, 6]} scale={2} />
      <Lightformer form="rect" intensity={3} position={[-1.2, 0, -4]} scale={[0.15, 8, 1]} />
      <Lightformer form="rect" intensity={3} position={[1.2, 0, -4]} scale={[0.15, 8, 1]} />
    </Environment>
  );
}

/** gsap ticker drives r3f (after Lenis), so scroll and 3D are in the same frame */
function Driver() {
  const advance = useThree((s) => s.advance);
  useEffect(() => {
    let last = 0;
    const tick = () => {
      const now = performance.now();
      const st = useStore.getState();
      if (!st.entered) {
        if (now - last < 250) return; // 4 fps behind the gate
      } else if (RANGE.end > 0 && VIEW.y > RANGE.end + 0.25 * VIEW.h) {
        return; // nothing of this layer is on screen
      }
      last = now;
      advance(now / 1000); // r3f "never" mode uses the timestamp as clock time: give it seconds
    };
    gsap.ticker.add(tick);
    return () => gsap.ticker.remove(tick);
  }, [advance]);
  return null;
}

/** compile everything behind the preloader, never more than ~2.5 s */
function Warm() {
  const { gl, scene, camera } = useThree();
  useEffect(() => {
    let done = false;
    const finish = () => {
      if (done) return;
      done = true;
      useStore.getState().setReady();
    };
    const hard = setTimeout(finish, 7000);
    labelsReady.then(async () => {
      const cap = new Promise((r) => setTimeout(r, 2500));
      // temporarily show everything so its programs compile
      const hidden: THREE.Object3D[] = [];
      scene.traverse((o) => {
        if (!o.visible) {
          hidden.push(o);
          o.visible = true;
        }
      });
      try {
        await Promise.race([gl.compileAsync(scene, camera), cap]);
      } catch {
        /* ignore */
      }
      hidden.forEach((o) => (o.visible = false));
      finish();
    });
    return () => clearTimeout(hard);
  }, [gl, scene, camera]);
  return null;
}

export default function Scene() {
  const [dpr, setDpr] = useState(1.5);
  const [max, setMax] = useState(2);
  const [floor, setFloor] = useState(1);
  const entered = useStore((s) => s.entered);
  useEffect(() => {
    const mobile = window.innerWidth < 768;
    const m = Math.min(2, window.devicePixelRatio || 1);
    setMax(m);
    setFloor(Math.min(m, mobile ? 1.25 : 1));
    setDpr(Math.min(m, mobile ? 1.6 : 2));
  }, []);

  return (
    <div id="gl" aria-hidden>
      <Canvas
        frameloop="never"
        dpr={dpr}
        gl={{ alpha: true, antialias: true, powerPreference: "high-performance" }}
        camera={{ position: [0, 0, 10], fov: 30, near: 0.1, far: 60 }}
        onCreated={({ gl }) => {
          gl.toneMapping = THREE.NeutralToneMapping;
          gl.toneMappingExposure = 1.05;
          gl.setClearColor(0x000000, 0);
          if (process.env.NODE_ENV === "production") gl.debug.checkShaderErrors = false;
        }}
      >
        {entered && (
          <PerformanceMonitor
            flipflops={3}
            onChange={({ factor }) => setDpr(Math.round((floor + (max - floor) * factor) * 4) / 4)}
            onFallback={() => setDpr(floor)}
          />
        )}
        <Driver />
        <Warm />
        <Lights />
        <Studio />
        <Tide />
        <Cans />
        <Garnish />
        <Storm />
      </Canvas>
    </div>
  );
}
