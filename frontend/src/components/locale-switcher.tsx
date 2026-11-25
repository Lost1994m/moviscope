"use client";

import { localeNames, locales, type Locale, messages } from "@/i18n/messages";
import { usePathname, useRouter } from "next/navigation";

export function LocaleSwitcher({ locale }: { locale: Locale }) {
  const pathname = usePathname();
  const router = useRouter();

  function changeLocale(nextLocale: string) {
    document.cookie = `moviscope_locale=${nextLocale}; Path=/; Max-Age=31536000; SameSite=Lax`;
    const segments = pathname.split("/");
    segments[1] = nextLocale;
    router.push(segments.join("/") || `/${nextLocale}`);
  }

  return (
    <label className="language-control">
      <span className="visually-hidden">{messages[locale].localeNames}</span>
      <select
        aria-label={messages[locale].localeNames}
        onChange={(event) => changeLocale(event.target.value)}
        value={locale}
      >
        {locales.map((code) => (
          <option key={code} value={code}>
            {localeNames[code]}
          </option>
        ))}
      </select>
    </label>
  );
}
