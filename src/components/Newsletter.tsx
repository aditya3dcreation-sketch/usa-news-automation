"use client";

import { useState } from "react";
import { IS_SAMPLE_CONTENT } from "@/data/news";

export function Newsletter() {
  const [sent, setSent] = useState(false);

  return (
    <footer id="newsletter" className="bg-ink text-paper">
      <div className="grid gap-10 px-5 py-20 md:grid-cols-2 md:px-10">
        <div>
          <p className="caps mb-4 text-gold">The Morning Fifty</p>
          <h2 className="font-serif text-4xl leading-tight font-bold md:text-5xl">
            One email. Every state. Before your coffee.
          </h2>
          <p className="mt-4 max-w-md text-paper/70">
            A five-minute briefing assembled overnight by our automated desk, checked by editors.
          </p>
        </div>

        <form
          className="self-end"
          onSubmit={(e) => {
            e.preventDefault();
            setSent(true);
          }}
        >
          {sent ? (
            <p className="font-serif text-2xl text-gold" role="status">
              Thanks — you&apos;re on the list (demo form, nothing was sent).
            </p>
          ) : (
            <div className="flex flex-col gap-3 sm:flex-row">
              <label htmlFor="email" className="sr-only">
                Email address
              </label>
              <input
                id="email"
                type="email"
                required
                placeholder="you@example.com"
                className="flex-1 rounded-full border border-paper/30 bg-transparent px-6 py-4 text-paper placeholder:text-paper/40 focus:border-gold focus:outline-none"
              />
              <button
                type="submit"
                className="caps rounded-full bg-red px-8 py-4 transition hover:bg-paper hover:text-ink"
              >
                Sign up
              </button>
            </div>
          )}
        </form>
      </div>

      <div className="flex flex-col gap-2 border-t border-paper/15 px-5 py-6 text-xs text-paper/50 md:flex-row md:justify-between md:px-10">
        <span>© {new Date().getFullYear()} The Fifty Ledger</span>
        {IS_SAMPLE_CONTENT && (
          <span>All headlines on this page are sample content for layout preview.</span>
        )}
      </div>
    </footer>
  );
}
