import type { Metadata } from "next";
import { headers } from "next/headers";
import "./globals.css";

import { getSiteOrigin } from "@/lib/site-url";

export const metadata: Metadata = {
  metadataBase: new URL(getSiteOrigin()),
  title: {
    default: "MOVISCOPE — Discover. Explore. Watch.",
    template: "%s | MOVISCOPE",
  },
  description:
    "Discover movies and series with MOVISCOPE, and find verified websites offering legal viewing options.",
  openGraph: {
    type: "website",
    siteName: "MOVISCOPE",
    title: "MOVISCOPE — Discover. Explore. Watch.",
    description:
      "Discover movies and series, explore official trailers, and find verified legal viewing options.",
    url: "/",
  },
  twitter: {
    card: "summary",
    title: "MOVISCOPE — Discover. Explore. Watch.",
    description:
      "Discover movies and series, explore official trailers, and find verified legal viewing options.",
  },
};

const rtlLocales = new Set(["ar"]);

export default async function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  const requestHeaders = await headers();
  const locale = requestHeaders.get("x-moviscope-locale") ?? "en";
  return (
    <html lang={locale} dir={rtlLocales.has(locale) ? "rtl" : "ltr"}>
      <body>{children}</body>
    </html>
  );
}
