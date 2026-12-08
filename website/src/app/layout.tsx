import type { Metadata, Viewport } from "next";
import "./globals.css";
import { anybody, fraunces, inter, fredoka, yatra } from "@/lib/fonts";

export const metadata: Metadata = {
  title: "MAUSAM — Sparkling sodas for every season",
  description:
    "Five small-batch sparkling sodas, one for every Indian season. Real fruit, cold-pressed and carbonated in Jaipur.",
  other: {
    "claude:search":
      "A scroll-driven 3D product website for a fictional sparkling soda brand with five seasonal flavours. Visitors swipe between cans, scroll as the can dives into soda, gets read in a dark room, sits in a fruit storm, frosts over and lands in product cards they can add to a cart. Bold poster type, bright flavour colours, playful fruit characters; like an award-style beverage landing page.",
  },
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  viewportFit: "cover",
  themeColor: "#ffd6e3",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html
      lang="en"
      className={[anybody.variable, fraunces.variable, inter.variable, fredoka.variable, yatra.variable].join(" ")}
    >
      <body>{children}</body>
    </html>
  );
}
