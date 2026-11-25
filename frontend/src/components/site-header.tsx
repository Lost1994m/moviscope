import Link from "next/link";

import { messages, type Locale } from "@/i18n/messages";
import { BrandLogo } from "@/components/brand-logo";
import { LocaleSwitcher } from "@/components/locale-switcher";

const navigationKeys = [
  ["movie", "movies"],
  ["series", "series"],
  ["anime", "anime"],
  ["animation", "animation"],
  ["documentary", "documentaries"],
] as const;

export function SiteHeader({ locale }: { locale: Locale }) {
  const copy = messages[locale];
  return (
    <header className="site-header">
      <Link className="brand" href={`/${locale}`} aria-label="MOVISCOPE">
        <BrandLogo />
      </Link>
      <nav className="main-nav" aria-label="Main navigation">
        {navigationKeys.map(([type, key]) => (
          <Link
            href={`/${locale}/catalog?type=${type}`}
            key={type}
          >
            {copy[key]}
          </Link>
        ))}
        <Link href={`/${locale}/catalog?premieres=true`}>{copy.premieres}</Link>
      </nav>
      <form className="header-search" action={`/${locale}/catalog`}>
        <label className="visually-hidden" htmlFor={`search-${locale}`}>
          {copy.searchPlaceholder}
        </label>
        <input
          id={`search-${locale}`}
          name="q"
          placeholder={copy.searchPlaceholder}
          type="search"
        />
        <button type="submit">{copy.searchButton}</button>
      </form>
      <LocaleSwitcher locale={locale} />
      <Link className="header-account" href={`/${locale}/account`}>
        {copy.account}
      </Link>
      <Link className="header-account" href={`/${locale}/partner`}>
        {copy.partnerPortal}
      </Link>
    </header>
  );
}
