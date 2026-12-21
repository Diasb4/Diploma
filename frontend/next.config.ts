import type { NextConfig } from "next";

const apiUrl = (process.env.MAS_API_URL ?? "http://127.0.0.1:8000").replace(
  /\/$/,
  "",
);

const config: NextConfig = {
  async rewrites() {
    return [
      { source: "/api/v1/:path*", destination: `${apiUrl}/api/v1/:path*` },
    ];
  },
};

export default config;
