import type { Metadata } from "next";
import { notFound } from "next/navigation";

import { ContentCard } from "@/components/content-card";
import { SiteFooter } from "@/components/site-footer";
import { SiteHeader } from "@/components/site-header";
import { getContents, getGenres } from "@/lib/api";
import { isLocale, messages } from "@/i18n/messages";

export const dynamic = "force-dynamic";

export async function generateMetadata({
  params,
}: {
  params: Promise<{ locale: string }>;
}): Promise<Metadata> {
  const { locale } = await params;
  if (!isLocale(locale)) return {};
  return {
    title: messages[locale].allTitles,
    alternates: {
      canonical: `/${locale}/catalog`,
      languages: Object.fromEntries(
        Object.keys(messages).map((code) => [code, `/${code}/catalog`]),
      ),
    },
  };
}

type SearchParams = {
  q?: string;
  type?: string;
  genre?: string;
  year?: string;
  sort?: string;
  page?: string;
  premieres?: string;
};

export default async function CatalogPage({
  params,
  searchParams,
}: {
  params: Promise<{ locale: string }>;
  searchParams: Promise<SearchParams>;
}) {
  const [{ locale: localeParam }, filters] = await Promise.all([
    params,
    searchParams,
  ]);
  if (!isLocale(localeParam)) notFound();
  const locale = localeParam;
  const copy = messages[locale];
  const [page, genres] = await Promise.all([
    getContents(locale, {
      q: filters.q,
      type: filters.type,
      genre: filters.genre,
      year: filters.year,
      sort: filters.sort,
      page: filters.page,
      premieres: filters.premieres,
    }),
    getGenres(locale),
  ]);
  const pageNumber = Number(filters.page ?? 1);
  const buildPageUrl = (pageValue: number) => {
    const query = new URLSearchParams();
    for (const [key, value] of Object.entries(filters)) {
      if (value) query.set(key, value);
    }
    if (pageValue > 1) query.set("page", String(pageValue));
    else query.delete("page");
    const suffix = query.toString();
    return `/${locale}/catalog${suffix ? `?${suffix}` : ""}`;
  };

  return (
    <>
      <SiteHeader locale={locale} />
      <main className="page-container">
        <div className="page-title">
          <p className="eyebrow">{copy.tagline}</p>
          <h1>{copy.allTitles}</h1>
          <p className="result-count">{page.count} {copy.results}</p>
        </div>
        <form className="filter-bar" action={`/${locale}/catalog`}>
          <label>
            <span>{copy.searchButton}</span>
            <input
              name="q"
              defaultValue={filters.q}
              placeholder={copy.searchPlaceholder}
            />
          </label>
          <label>
            <span>{copy.filterGenre}</span>
            <select name="genre" defaultValue={filters.genre ?? ""}>
              <option value="">—</option>
              {genres.map((genre) => (
                <option key={genre.slug} value={genre.slug}>
                  {genre.name}
                </option>
              ))}
            </select>
          </label>
          <label>
            <span>{copy.filterYear}</span>
            <input
              name="year"
              inputMode="numeric"
              pattern="[0-9]{4}"
              defaultValue={filters.year}
              placeholder="2026"
            />
          </label>
          <label>
            <span>{copy.sortBy}</span>
            <select name="sort" defaultValue={filters.sort ?? "newest"}>
              <option value="newest">{copy.newest}</option>
              <option value="rating">{copy.highestRated}</option>
              <option value="title">{copy.title}</option>
            </select>
          </label>
          {filters.type && <input type="hidden" name="type" value={filters.type} />}
          {filters.premieres && (
            <input type="hidden" name="premieres" value={filters.premieres} />
          )}
          <button className="primary-button" type="submit">
            {copy.applyFilters}
          </button>
        </form>

        {page.results.length ? (
          <div className="content-grid catalog-grid">
            {page.results.map((item) => (
              <ContentCard content={item} key={item.id} locale={locale} />
            ))}
          </div>
        ) : (
          <div className="empty-state">
            <span className="empty-symbol" aria-hidden="true">✦</span>
            <h2>{copy.noResults}</h2>
            <p>{copy.noResultsHint}</p>
          </div>
        )}
        <nav className="pagination" aria-label="Pagination">
          {page.previous && (
            <a className="secondary-button" href={buildPageUrl(pageNumber - 1)}>
              ← Previous
            </a>
          )}
          <span>{pageNumber}</span>
          {page.next && (
            <a className="secondary-button" href={buildPageUrl(pageNumber + 1)}>
              Next →
            </a>
          )}
        </nav>
      </main>
      <SiteFooter locale={locale} />
    </>
  );
}
