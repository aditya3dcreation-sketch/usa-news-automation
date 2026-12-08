/** @type {import('next').NextConfig} */
const nextConfig = {
  output: "export",
  images: { unoptimized: true },
  reactStrictMode: false,
  // e.g. BASE_PATH=/usa-news-automation for GitHub Pages project sites
  basePath: process.env.BASE_PATH || "",
};
export default nextConfig;
