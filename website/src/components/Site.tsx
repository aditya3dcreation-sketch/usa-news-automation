"use client";
import { useCallback, useEffect } from "react";
import dynamic from "next/dynamic";
import { FLAVOURS } from "@/lib/data";
import { useStore } from "@/lib/store";
import { VIEW, measureView } from "@/lib/rig";
import { initScroll, buildDirector, lenis } from "@/lib/scroll";
import Gate from "./Gate";
import Nav, { Toast } from "./Nav";
import Hero from "./Hero";
import { Backdrops, Dive, Read, Taste, Cold } from "./Sections";
import Range from "./Range";
import Footer from "./Footer";

// request the 3D chunk as soon as this module loads
const scenePromise = typeof window !== "undefined" ? import("@/three/Scene") : null;
const Scene = dynamic(() => scenePromise || import("@/three/Scene"), { ssr: false });

function applyTheme(i: number) {
  const f = FLAVOURS[i];
  const s = document.documentElement.style;
  s.setProperty("--accent", f.colors.accent);
  s.setProperty("--deep", f.colors.deep);
  s.setProperty("--soft", f.colors.soft);
  const meta = document.querySelector('meta[name="theme-color"]');
  if (meta) meta.setAttribute("content", f.colors.soft);
}

export default function Site() {
  useEffect(() => {
    initScroll();
    applyTheme(useStore.getState().active);
    const unsub = useStore.subscribe((s, p) => {
      if (s.active !== p.active) applyTheme(s.active);
    });

    let built = false;
    const build = () => {
      built = true;
      buildDirector();
    };
    document.fonts.ready.then(build);
    const fallback = setTimeout(() => !built && build(), 3000);

    let lastW = window.innerWidth;
    let timer: ReturnType<typeof setTimeout>;
    const resize = () => {
      clearTimeout(timer);
      timer = setTimeout(() => {
        const w = window.innerWidth;
        // URL-bar height changes on phones: ignore
        if (VIEW.touch && w === lastW) return;
        lastW = w;
        measureView();
        buildDirector();
      }, 180);
    };
    window.addEventListener("resize", resize);
    return () => {
      unsub();
      clearTimeout(fallback);
      window.removeEventListener("resize", resize);
    };
  }, []);

  const onOpen = useCallback(() => {
    useStore.getState().setEntered();
    document.documentElement.classList.add("entered");
    lenis?.start();
  }, []);

  return (
    <>
      <div id="vh-probe" aria-hidden />
      <Backdrops />
      <Scene />
      <Nav />
      <Toast />
      <main>
        <Hero />
        <Dive />
        <Read />
        <Taste />
        <Cold />
        <Range />
      </main>
      <Footer />
      <div className="grain" aria-hidden />
      <Gate onOpen={onOpen} />
    </>
  );
}
