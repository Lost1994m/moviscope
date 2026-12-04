import { dirname } from "node:path";
import { fileURLToPath } from "node:url";
import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  outputFileTracingRoot: dirname(fileURLToPath(import.meta.url)),
  skipTrailingSlashRedirect: true,
  async rewrites() {
    const apiProxyBaseUrl = process.env.API_PROXY_BASE_URL?.replace(/\/+$/, "");
    if (!apiProxyBaseUrl) return [];

    return [
      {
        source: "/admin",
        destination: `${apiProxyBaseUrl}/admin/`,
      },
      {
        source: "/admin/:path*",
        destination: `${apiProxyBaseUrl}/admin/:path*/`,
      },
      {
        source: "/static/:path*",
        destination: `${apiProxyBaseUrl}/static/:path*`,
      },
      {
        source: "/api/:path*",
        destination: `${apiProxyBaseUrl}/api/:path*/`,
      },
    ];
  },
};

export default nextConfig;
