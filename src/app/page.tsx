"use client";

import { useSmoothScroll } from "@/hooks/useSmoothScroll";
import { Masthead } from "@/components/Masthead";
import { LeadStory } from "@/components/LeadStory";
import { TopStories } from "@/components/TopStories";
import { Regions } from "@/components/Regions";
import { Numbers } from "@/components/Numbers";
import { Newsletter } from "@/components/Newsletter";

export default function Home() {
  useSmoothScroll();

  return (
    <main>
      <Masthead />
      <LeadStory />
      <Numbers />
      <TopStories />
      <Regions />
      <Newsletter />
    </main>
  );
}
