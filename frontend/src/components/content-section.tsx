import Link from "next/link";

import { messages, type Locale } from "@/i18n/messages";
import type { ContentCard as ContentCardData } from "@/lib/api";
import { ContentCard } from "@/components/content-card";

export function ContentSection({
  title,
  content,
  locale,
  query,
}: {
  title: string;
  content: ContentCardData[];
  locale: Locale;
  query?: string;
}) {
  const copy = messages[locale];
  return (
    <section className="content-section">
      <div className="section-heading">
        <h2>{title}</h2>
        {content.length > 0 && (
          <Link href={`/${locale}/catalog${query ? `?${query}` : ""}`}>
            {copy.allTitles} →
          </Link>
        )}
      </div>
      {content.length ? (
        <div className="content-grid">
          {content.map((item) => (
            <ContentCard content={item} key={item.id} locale={locale} />
          ))}
        </div>
      ) : (
        <p className="empty-note">{copy.noResultsHint}</p>
      )}
    </section>
  );
}
