import Link from "next/link";
import { notFound } from "next/navigation";

import { SiteFooter } from "@/components/site-footer";
import { SiteHeader } from "@/components/site-header";
import { FavoriteButton } from "@/components/favorite-button";
import { getContent } from "@/lib/api";
import {
  getContentKindLabel,
  getLocaleName,
  messages,
  type Locale,
} from "@/i18n/messages";

export async function ContentDetailPage({
  locale,
  slug,
  kind,
}: {
  locale: Locale;
  slug: string;
  kind: "movie" | "series";
}) {
  let content;
  try {
    content = await getContent(locale, slug);
  } catch (error) {
    if (
      error instanceof Error &&
      error.message.includes("(404)")
    ) {
      notFound();
    }
    throw error;
  }
  if (content.kind !== kind && !(kind === "movie" && content.kind !== "series")) {
    notFound();
  }
  const copy = messages[locale];
  const formatDate = (value: string) =>
    new Intl.DateTimeFormat(locale, { dateStyle: "medium" }).format(
      new Date(`${value}T12:00:00Z`),
    );
  return (
    <>
      <SiteHeader locale={locale} />
      <main className="detail-page">
        <Link className="back-link" href={`/${locale}/catalog`}>
          ← {copy.backToCatalog}
        </Link>
        <section
          className="detail-hero"
          style={
            content.backdrop_url
              ? { backgroundImage: `linear-gradient(90deg, #172536 10%, rgba(23,37,54,.75) 58%, rgba(23,37,54,.15)), url("${content.backdrop_url}")` }
              : undefined
          }
        >
          <div className="detail-copy">
            <p className="eyebrow">{getContentKindLabel(content.kind, locale)}</p>
            <h1>{content.title}</h1>
            {content.is_demo && (
              <span className="demo-badge detail-demo-badge">{copy.demoLabel}</span>
            )}
            {content.locale_used !== locale && (
              <p className="translation-note">
                {content.locale_used === "original"
                  ? copy.contentFallback
                  : `${copy.availableIn} ${getLocaleName(content.locale_used)}`}
              </p>
            )}
            <div className="detail-meta">
              {content.release_year && <span>{content.release_year}</span>}
              {content.duration_minutes && (
                <span>{content.duration_minutes} {copy.minutes}</span>
              )}
              {content.age_rating && <span>{content.age_rating}</span>}
              {content.rating && <span>★ {content.rating}</span>}
            </div>
            <p className="original-title">
              {copy.originalTitle}: {content.original_title}
            </p>
            <p className="detail-synopsis">
              {content.synopsis || copy.noResultsHint}
            </p>
            <div className="genre-list">
              {content.genres.map((genre) => (
                <Link
                  href={`/${locale}/catalog?genre=${encodeURIComponent(genre.slug)}`}
                  key={genre.slug}
                >
                  {genre.name}
                </Link>
              ))}
            </div>
            <FavoriteButton locale={locale} slug={content.slug} />
          </div>
        </section>

        {content.trailers.length > 0 && (
          <section className="detail-section">
            <h2>{copy.officialTrailer}</h2>
            <div className="trailer-grid">
              {content.trailers.map((trailer) => (
                <div className="trailer-frame" key={trailer.youtube_id}>
                  <iframe
                    src={trailer.embed_url}
                    title={`${copy.officialTrailer}: ${content.title}`}
                    allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"
                    referrerPolicy="strict-origin-when-cross-origin"
                    allowFullScreen
                  />
                </div>
              ))}
            </div>
          </section>
        )}

        {content.seasons.length > 0 && (
          <section className="detail-section">
            <h2>{copy.seasons}</h2>
            <div className="season-list">
              {content.seasons.map((season) => (
                <article className="season-card" key={season.number}>
                  <h3>{season.title || `${copy.seasons} ${season.number}`}</h3>
                  <p>{season.episodes.length} {copy.episodes.toLowerCase()}</p>
                  {season.episodes.map((episode) => (
                    <div className="episode-row" key={episode.number}>
                      <span>{episode.number}. {episode.title}</span>
                      {episode.release_date && (
                        <time dateTime={episode.release_date}>
                          {formatDate(episode.release_date)}
                        </time>
                      )}
                    </div>
                  ))}
                </article>
              ))}
            </div>
          </section>
        )}

        <section className="detail-section">
          <h2>{copy.whereToWatch}</h2>
          {content.viewing_options.length ? (
            <div className="partner-list">
              {content.viewing_options.map((option) => (
                <article
                  className="partner-option"
                  key={`${option.site_name}-${option.language}-${option.destination_url}`}
                >
                  <div>
                    <h3>{option.site_name}</h3>
                    <p>
                      {option.language.toUpperCase()}
                      {option.quality ? ` · ${option.quality}` : ""}
                    </p>
                  </div>
                  {option.sponsored && (
                    <span className="sponsored-label">{copy.sponsored}</span>
                  )}
                  <a
                    className="primary-button"
                    href={option.destination_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    aria-label={`${option.site_name}: ${copy.externalWarning}`}
                  >
                    {copy.whereToWatch} ↗
                  </a>
                  <p className="external-warning">{copy.externalWarning}</p>
                </article>
              ))}
            </div>
          ) : (
            <p className="empty-note">{copy.noResultsHint}</p>
          )}
        </section>
      </main>
      <SiteFooter locale={locale} />
    </>
  );
}
