import type { MetadataRoute } from "next";

import { locales } from "@/i18n/messages";

export default function sitemap(): MetadataRoute.Sitemap {
  const origin = new URL(
    process.env.NEXT_PUBLIC_SITE_URL ?? "http://localhost:3000",
  ).origin;
  const languages = Object.fromEntries(
    locales.map((locale) => [locale, `${origin}/${locale}`]),
  );
  return locales.flatMap((locale) => [
    {
      url: `${origin}/${locale}`,
      alternates: { languages },
    },
    {
      url: `${origin}/${locale}/catalog`,
      alternates: {
        languages: Object.fromEntries(
          locales.map((code) => [code, `${origin}/${code}/catalog`]),
        ),
      },
    },
  ]);
}
