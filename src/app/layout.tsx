import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "The Fifty Ledger — News from all 50 states",
  description:
    "An automated American news front page: top stories, regional coverage and daily briefings from coast to coast.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body className="grain">{children}</body>
    </html>
  );
}
