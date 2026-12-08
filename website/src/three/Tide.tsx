"use client";
import { useMemo, useRef } from "react";
import { useFrame } from "@react-three/fiber";
import * as THREE from "three";
import { FLAVOURS } from "@/lib/data";
import { RIG, VIEW } from "@/lib/rig";
import { useStore } from "@/lib/store";

const CAM_Z = 10;
const TAN = Math.tan(THREE.MathUtils.degToRad(15));

const vert = /* glsl */ `
varying vec2 vUv;
void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }
`;

const frag = /* glsl */ `
uniform float uDive, uDeep, uDrain, uTime, uFront, uAspect;
uniform vec3 uBeer, uGlow, uFoam, uDark;
varying vec2 vUv;
float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7))) * 43758.5453); }
float noise(vec2 p){
  vec2 i = floor(p), f = fract(p);
  vec2 u = f*f*(3.0-2.0*f);
  return mix(mix(hash(i), hash(i+vec2(1,0)), u.x), mix(hash(i+vec2(0,1)), hash(i+vec2(1,1)), u.x), u.y);
}
void main(){
  vec2 p = vUv*2.0-1.0;
  float x = p.x*uAspect;
  float level = -1.15 + 2.4*uDive;
  float surf = level + 0.022*sin(3.0*x+uTime) + 0.012*sin(7.5*x-1.3*uTime) + 0.006*sin(16.0*x+2.1*uTime);
  float foamTh = 0.06 + 0.012*sin(x*5.0+uTime*1.7) + 0.025*noise(vec2(x*9.0, uTime*0.4));
  float d = surf - p.y;
  if (d < 0.0) discard;
  vec3 col; float a;
  if (d < foamTh) {
    float cells = noise(vec2(x*46.0, p.y*46.0 + uTime*0.2));
    float cells2 = noise(vec2(x*18.0, p.y*18.0));
    col = mix(uFoam, uFoam*0.86, smoothstep(0.35,0.75,cells)*0.8 + cells2*0.2);
    col = mix(col, uBeer, smoothstep(foamTh*0.6, foamTh, d)*0.5);
    a = uFront > 0.5 ? 0.97 : 1.0;
    a *= smoothstep(0.0, 0.008, d);
  } else {
    float depth = clamp((d - foamTh)/1.3, 0.0, 1.0);
    col = mix(uGlow, uBeer, smoothstep(0.0,0.35,depth));
    col = mix(col, uBeer*0.42, smoothstep(0.35,1.0,depth));
    float shafts = pow(max(0.0, sin((x*1.1 + p.y*0.5)*8.0 + uTime*0.35)), 10.0) * 0.22 * (1.0-depth);
    float caust = pow(noise(vec2(x*7.0+uTime*0.5, p.y*7.0 - uTime*0.2)), 3.0) * 0.35 * (1.0 - smoothstep(0.0,0.35,depth));
    float specks = step(0.996, hash(floor(vec2(x, p.y)*90.0))) * 0.25;
    col += (shafts + caust + specks) * uGlow;
    col = mix(col, uDark*0.35, uDeep*0.85);
    a = uFront > 0.5 ? 0.2 + shafts*1.4 : 1.0;
  }
  a *= (1.0 - uDrain);
  if (a < 0.003) discard;
  gl_FragColor = vec4(col, a);
}
`;

function makeMat(front: boolean) {
  return new THREE.ShaderMaterial({
    vertexShader: vert,
    fragmentShader: frag,
    transparent: true,
    depthWrite: false,
    depthTest: !front ? true : false,
    uniforms: {
      uDive: { value: 0 },
      uDeep: { value: 0 },
      uDrain: { value: 0 },
      uTime: { value: 0 },
      uFront: { value: front ? 1 : 0 },
      uAspect: { value: 1.6 },
      uBeer: { value: new THREE.Color() },
      uGlow: { value: new THREE.Color() },
      uFoam: { value: new THREE.Color() },
      uDark: { value: new THREE.Color() },
    },
  });
}

const bubbleVert = /* glsl */ `
uniform float uRise, uDive, uSize;
attribute float aSpeed; attribute float aSize;
varying float vAlpha;
void main(){
  vec3 p = position;
  p.y = mod(p.y + uRise*aSpeed + 4.0, 8.0) - 4.0;
  p.x += sin(uRise*2.0*aSpeed + position.z*3.0)*0.05;
  vec4 mv = modelViewMatrix * vec4(p,1.0);
  gl_Position = projectionMatrix * mv;
  float ndcY = gl_Position.y / gl_Position.w;
  float level = -1.15 + 2.4*uDive;
  vAlpha = 1.0 - smoothstep(level-0.12, level-0.04, ndcY);
  float dof = abs(p.z) * 0.6;
  gl_PointSize = uSize * aSize * (1.0 + dof) / -mv.z;
  vAlpha *= 1.0 / (1.0 + dof*1.5);
}
`;
const bubbleFrag = /* glsl */ `
uniform float uFade;
varying float vAlpha;
void main(){
  vec2 c = gl_PointCoord - 0.5;
  float r = length(c);
  if (r > 0.5) discard;
  float ring = smoothstep(0.5,0.38,r) - smoothstep(0.38,0.1,r)*0.75;
  float hi = smoothstep(0.12,0.0,length(c-vec2(-0.15,-0.15)));
  gl_FragColor = vec4(vec3(1.0), (ring*0.7 + hi)*vAlpha*uFade);
}
`;

export default function Tide() {
  const back = useRef<THREE.Mesh>(null);
  const front = useRef<THREE.Mesh>(null);
  const bubbles = useRef<THREE.Points>(null);
  const backMat = useMemo(() => makeMat(false), []);
  const frontMat = useMemo(() => makeMat(true), []);
  const rise = useRef(0);

  const { geo: bubbleGeo, mat: bubbleMat } = useMemo(() => {
    const n = typeof window !== "undefined" && window.innerWidth < 768 ? 170 : 320;
    const pos = new Float32Array(n * 3), speed = new Float32Array(n), size = new Float32Array(n);
    for (let i = 0; i < n; i++) {
      pos[i * 3] = (Math.random() - 0.5) * 12;
      pos[i * 3 + 1] = (Math.random() - 0.5) * 8;
      pos[i * 3 + 2] = -3 + Math.random() * 6;
      speed[i] = 0.5 + Math.random();
      size[i] = 0.4 + Math.pow(Math.random(), 3) * 2.2;
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    geo.setAttribute("aSpeed", new THREE.BufferAttribute(speed, 1));
    geo.setAttribute("aSize", new THREE.BufferAttribute(size, 1));
    const mat = new THREE.ShaderMaterial({
      vertexShader: bubbleVert,
      fragmentShader: bubbleFrag,
      transparent: true,
      depthWrite: false,
      uniforms: { uRise: { value: 0 }, uDive: { value: 0 }, uSize: { value: 140 }, uFade: { value: 1 } },
    });
    return { geo, mat };
  }, []);

  const tmp = useMemo(() => ({ beer: new THREE.Color(), glow: new THREE.Color() }), []);

  useFrame((state, dt) => {
    const on = RIG.dive > 0.001 && RIG.drain < 0.999;
    if (back.current) back.current.visible = on;
    if (front.current) front.current.visible = on;
    if (bubbles.current) bubbles.current.visible = on && RIG.dive > 0.15;
    if (!on) return;
    const f = FLAVOURS[useStore.getState().active];
    const aspect = state.size.width / Math.max(1, state.size.height);
    tmp.beer.set(f.colors.liquid);
    tmp.glow.set(f.colors.liquid).lerp(new THREE.Color("#fff3d6"), 0.45);
    for (const [mesh, mat, z] of [
      [back.current, backMat, -6],
      [front.current, frontMat, 7],
    ] as const) {
      if (!mesh) continue;
      const d = CAM_Z - z;
      const h = 2 * TAN * d;
      mesh.position.set(0, 0, z);
      mesh.scale.set(h * aspect, h, 1);
      const u = mat.uniforms;
      u.uDive.value = RIG.dive;
      u.uDeep.value = RIG.deep;
      u.uDrain.value = RIG.drain;
      u.uTime.value = state.clock.elapsedTime;
      u.uAspect.value = aspect;
      (u.uBeer.value as THREE.Color).copy(tmp.beer);
      (u.uGlow.value as THREE.Color).copy(tmp.glow);
      (u.uFoam.value as THREE.Color).set(f.colors.foam);
      (u.uDark.value as THREE.Color).set(f.colors.deep);
    }
    rise.current += dt * (0.35 + Math.min(4, Math.abs(RIG.vel) / 500) * 0.4);
    bubbleMat.uniforms.uRise.value = rise.current;
    bubbleMat.uniforms.uDive.value = RIG.dive;
    bubbleMat.uniforms.uFade.value = 1 - RIG.drain;
    bubbleMat.uniforms.uSize.value = 140 * (VIEW.h / 900) * Math.min(2, state.viewport.dpr);
  });

  return (
    <>
      <mesh ref={back} material={backMat} renderOrder={-10} frustumCulled={false} visible={false}>
        <planeGeometry args={[1, 1]} />
      </mesh>
      <points ref={bubbles} geometry={bubbleGeo} material={bubbleMat} frustumCulled={false} renderOrder={5} visible={false} />
      <mesh ref={front} material={frontMat} renderOrder={20} frustumCulled={false} visible={false}>
        <planeGeometry args={[1, 1]} />
      </mesh>
    </>
  );
}
