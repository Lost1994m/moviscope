import Link from "next/link";
import { notFound } from "next/navigation";

import { ContentSection } from "@/components/content-section";
import { SiteFooter } from "@/components/site-footer";
import { SiteHeader } from "@/components/site-header";
import { getContents } from "@/lib/api";
import { isLocale, messages } from "@/i18n/messages";

export const dynamic = "force-dynamic";

export async function generateMetadata({
  params,
}: {
  params: Promise<{ locale: string }>;
}) {
  const { locale } = await params;
  if (!isLocale(locale)) return {};
  return {
    alternates: {
      canonical: `/${locale}`,
      languages: Object.fromEntries(
        Object.keys(messages).map((code) => [code, `/${code}`]),
      ),
    },
    openGraph: {
      locale,
      title: `${messages[locale].discover} | MOVISCOPE`,
      description: messages[locale].discoverCopy,
      url: `/${locale}`,
      siteName: "MOVISCOPE",
      type: "website",
    },
  };
}

export default async function LocalizedHome({
  params,
}: {
  params: Promise<{ locale: string }>;
}) {
  const { locale: localeParam } = await params;
  if (!isLocale(localeParam)) notFound();
  const locale = localeParam;
  const copy = messages[locale];
  const [featured, movies, series, anime] = await Promise.all([
    getContents(locale, { featured: "true", page: "1" }),
    getContents(locale, { type: "movie", page: "1" }),
    getContents(locale, { type: "series", page: "1" }),
    getContents(locale, { type: "anime", page: "1" }),
  ]);
  return (
    <>
      <SiteHeader locale={locale} />
      <main>
        <section className="hero">
          <div className="hero-content">
            <p className="eyebrow">{copy.tagline}</p>
            <h1>{copy.discover}</h1>
            <p className="hero-copy">{copy.discoverCopy}</p>
            <Link className="primary-button" href={`/${locale}/catalog`}>
              {copy.allTitles} <span aria-hidden="true">→</span>
            </Link>
          </div>
          {featured.results[0]?.poster_url && (
            <div
              className="hero-art"
              role="img"
              aria-label={featured.results[0].title}
              style={{
                backgroundImage: `linear-gradient(90deg, #172536 0%, transparent 100%), url("${featured.results[0].poster_url}")`,
              }}
            />
          )}
        </section>
        <div className="home-sections">
          <ContentSection
            title={copy.featured}
            content={featured.results.slice(0, 6)}
            locale={locale}
            query="featured=true"
          />
          <ContentSection
            title={copy.popular}
            content={movies.results.slice(0, 6)}
            locale={locale}
            query="type=movie&sort=rating"
          />
          <ContentSection
            title={copy.series}
            content={series.results.slice(0, 6)}
            locale={locale}
            query="type=series"
          />
          <ContentSection
            title={copy.anime}
            content={anime.results.slice(0, 6)}
            locale={locale}
            query="type=anime"
          />
        </div>
      </main>
      <SiteFooter locale={locale} />
    </>
  );
}
