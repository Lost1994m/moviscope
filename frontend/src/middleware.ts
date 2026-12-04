import { NextRequest, NextResponse } from "next/server";

import { locales } from "@/i18n/messages";

export function middleware(request: NextRequest) {
  const configuredOrigin = process.env.NEXT_PUBLIC_SITE_URL;
  let canonicalOrigin = "https://moviscope.uz";
  if (configuredOrigin) {
    try {
      const configuredUrl = new URL(configuredOrigin);
      if (
        configuredUrl.protocol === "https:" &&
        configuredUrl.hostname !== "localhost" &&
        configuredUrl.hostname !== "127.0.0.1" &&
        !configuredUrl.hostname.endsWith(".vercel.app")
      ) {
        canonicalOrigin = configuredUrl.origin;
      }
    } catch {
      // Keep the production domain when an invalid deployment override is set.
    }
  }
  if (process.env.NODE_ENV === "production" && canonicalOrigin) {
    const canonicalUrl = new URL(canonicalOrigin);
    const isPublicHttpsOrigin =
      canonicalUrl.protocol === "https:" &&
      canonicalUrl.hostname !== "localhost" &&
      canonicalUrl.hostname !== "127.0.0.1";
    if (isPublicHttpsOrigin && request.nextUrl.host !== canonicalUrl.host) {
      const target = new URL(
        `${request.nextUrl.pathname}${request.nextUrl.search}`,
        canonicalUrl.origin,
      );
      return NextResponse.redirect(target, 308);
    }
  }

  const firstSegment = request.nextUrl.pathname.split("/")[1];
  if (!firstSegment) {
    const savedLocale =
      request.cookies.get("moviscope_locale")?.value ??
      request.cookies.get("trailer_locale")?.value;
    const country =
      request.headers.get("x-vercel-ip-country") ??
      request.headers.get("cf-ipcountry") ??
      "";
    const countryLocales: Record<string, (typeof locales)[number]> = {
      UZ: "uz",
      RU: "ru",
      TR: "tr",
      SA: "ar",
      AE: "ar",
      EG: "ar",
      ES: "es",
      MX: "es",
      AR: "es",
      FR: "fr",
      DE: "de",
      CN: "zh",
      IN: "hi",
    };
    const preferredLocale = locales.includes(
      savedLocale as (typeof locales)[number],
    )
      ? savedLocale
      : countryLocales[country.toUpperCase()] ?? "en";
    const redirectOrigin =
      process.env.NODE_ENV === "production" ? canonicalOrigin : request.url;
    return NextResponse.redirect(
      new URL(`/${preferredLocale}`, redirectOrigin),
    );
  }

  const requestHeaders = new Headers(request.headers);
  const locale = locales.includes(firstSegment as (typeof locales)[number])
    ? firstSegment
    : "en";
  requestHeaders.set("x-moviscope-locale", locale);
  return NextResponse.next({ request: { headers: requestHeaders } });
}

export const config = {
  matcher: ["/((?!api|_next/static|_next/image|favicon.ico|.*\\..*).*)"],
};
