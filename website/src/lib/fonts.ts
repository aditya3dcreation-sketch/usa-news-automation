import { Anybody, Fraunces, Inter_Tight, Fredoka, Yatra_One } from "next/font/google";

export const anybody = Anybody({ subsets: ["latin"], axes: ["wdth"], variable: "--f-display", display: "swap" });
export const fraunces = Fraunces({ subsets: ["latin"], style: ["normal", "italic"], variable: "--f-serif", display: "swap" });
export const inter = Inter_Tight({ subsets: ["latin"], variable: "--f-body", display: "swap" });
export const fredoka = Fredoka({ subsets: ["latin"], weight: ["500", "700"], variable: "--f-logo", display: "swap" });
export const yatra = Yatra_One({ subsets: ["devanagari", "latin"], weight: "400", variable: "--f-deva", display: "swap" });

export const FONT = {
  display: anybody.style.fontFamily,
  serif: fraunces.style.fontFamily,
  body: inter.style.fontFamily,
  logo: fredoka.style.fontFamily,
  deva: yatra.style.fontFamily,
};
