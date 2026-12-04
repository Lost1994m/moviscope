import type { Locale } from "@/i18n/messages";
import { getDemoContent, getDemoContents, getDemoGenres } from "@/lib/demo-data";

export type Genre = {
  slug: string;
  name: string;
};

export type ContentCard = {
  id: number;
  slug: string;
  kind: "movie" | "series" | "anime" | "animation" | "documentary";
  title: string;
  original_title: string;
  synopsis: string;
  locale_used: string;
  release_date: string | null;
  release_year: number | null;
  country_code: string;
  rating: string | null;
  poster_url: string;
  is_demo: boolean;
  genres: Genre[];
};

export type ContentDetail = ContentCard & {
  backdrop_url: string;
  duration_minutes: number | null;
  age_rating: string;
  trailers: { youtube_id: string; embed_url: string; source_url: string }[];
  viewing_options: {
    site_name: string;
    site_url: string;
    destination_url: string;
    language: string;
    quality: string;
    sponsored: boolean;
  }[];
  seasons: {
    number: number;
    title: string;
    episodes: {
      number: number;
      title: string;
      release_date: string | null;
    }[];
  }[];
};

export type PageResult<T> = {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
};

function apiBase() {
  const base =
    process.env.API_INTERNAL_BASE_URL ??
    process.env.NEXT_PUBLIC_API_BASE_URL ??
    "http://localhost:8000/api";
  return base.replace(/\/$/, "");
}

async function request<T>(path: string): Promise<T> {
  const response = await fetch(`${apiBase()}/v1/${path}`, {
    cache: "no-store",
    signal: AbortSignal.timeout(10_000),
  });
  if (!response.ok) {
    const error = new Error(
      `MOVISCOPE API request failed (${response.status}): ${path}`,
    );
    Object.assign(error, { status: response.status });
    throw error;
  }
  return response.json() as Promise<T>;
}

function isBackendUnavailable(error: unknown): boolean {
  if (error instanceof TypeError) return true;
  return (
    error instanceof Error &&
    (error.name === "TimeoutError" ||
      ("status" in error &&
        typeof error.status === "number" &&
        error.status >= 500))
  );
}

export function getContents(
  locale: Locale,
  params: Record<string, string | undefined> = {},
): Promise<PageResult<ContentCard>> {
  const search = new URLSearchParams({ locale });
  for (const [key, value] of Object.entries(params)) {
    if (value) search.set(key, value);
  }
  return request<PageResult<ContentCard>>(`contents/?${search.toString()}`)
    .then((result) => {
      if (result.count === 0) return getDemoContents(locale, params);
      return result;
    })
    .catch((error: unknown) => {
      if (!isBackendUnavailable(error)) throw error;
      return getDemoContents(locale, params);
    });
}

export function getGenres(locale: Locale): Promise<Genre[]> {
  return request<Genre[]>(`genres/?locale=${locale}`).catch((error: unknown) => {
    if (!isBackendUnavailable(error)) throw error;
    return getDemoGenres();
  });
}

export function getContent(locale: Locale, slug: string): Promise<ContentDetail> {
  return request<ContentDetail>(
    `contents/${encodeURIComponent(slug)}/?locale=${locale}`,
  ).catch((error: unknown) => {
    if (!isBackendUnavailable(error)) throw error;
    const content = getDemoContent(slug);
    if (content) return content;
    throw new Error(`MOVISCOPE API request failed (404): contents/${slug}/`);
  });
}
