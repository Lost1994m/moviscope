import Link from "next/link";

import {
  getContentKindLabel,
  getLocaleName,
  messages,
  type Locale,
} from "@/i18n/messages";
import type { ContentCard as ContentCardData } from "@/lib/api";

export function ContentCard({
  content,
  locale,
}: {
  content: ContentCardData;
  locale: Locale;
}) {
  const href = `/${locale}/${content.kind === "series" ? "series" : "movie"}/${content.slug}`;
  return (
    <article className="content-card">
      <Link href={href} className="poster-link">
        <div
          className={`poster ${content.poster_url ? "poster-image" : ""}`}
          role="img"
          aria-label={content.title}
          style={
            content.poster_url
              ? { backgroundImage: `url("${content.poster_url}")` }
              : undefined
          }
        >
          {!content.poster_url && (
            <span className="poster-placeholder">
              {getContentKindLabel(content.kind, locale)}
            </span>
          )}
          {content.is_demo && (
            <span className="demo-badge">{messages[locale].demoLabel}</span>
          )}
          {content.rating && <span className="poster-rating">★ {content.rating}</span>}
        </div>
        <h3>{content.title}</h3>
      </Link>
      <p className="card-meta">
        {content.release_year ?? "—"}
        {content.genres.length > 0 && ` · ${content.genres[0].name}`}
      </p>
      {content.locale_used !== locale && (
        <span className="translation-note">
          {content.locale_used === "original"
            ? messages[locale].contentFallback
            : `${messages[locale].availableIn} ${getLocaleName(content.locale_used)}`}
        </span>
      )}
    </article>
  );
}
