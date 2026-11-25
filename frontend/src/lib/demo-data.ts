import type { Locale } from "@/i18n/messages";
import type {
  ContentCard,
  ContentDetail,
  Genre,
  PageResult,
} from "@/lib/api";

const poster = (start: string, end: string, accent: string) => {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 900"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop stop-color="${start}"/><stop offset="1" stop-color="${end}"/></linearGradient><radialGradient id="r"><stop stop-color="${accent}" stop-opacity=".85"/><stop offset="1" stop-color="${accent}" stop-opacity="0"/></radialGradient></defs><rect width="600" height="900" fill="url(%23g)"/><circle cx="430" cy="285" r="290" fill="url(%23r)"/><path d="M0 690 210 430l120 140 95-110 175 220v220H0Z" fill="${accent}" opacity=".28"/><path d="M0 780 200 590l115 100 130-150 155 150v210H0Z" fill="#101b2c" opacity=".42"/></svg>`;
  return `data:image/svg+xml,${encodeURIComponent(svg)}`;
};

const demoGenres: Genre[] = [
  { slug: "adventure", name: "Adventure" },
  { slug: "drama", name: "Drama" },
  { slug: "fantasy", name: "Fantasy" },
  { slug: "science-fiction", name: "Science Fiction" },
  { slug: "animation", name: "Animation" },
  { slug: "documentary", name: "Documentary" },
];

const demoContents: ContentDetail[] = [
  {
    id: 1,
    slug: "demo-beyond-the-horizon",
    kind: "movie",
    title: "DEMO: Beyond the Horizon",
    original_title: "DEMO: Beyond the Horizon",
    synopsis:
      "A fictional test adventure about a small crew searching for a new home among the stars.",
    locale_used: "original",
    release_date: "2025-06-12",
    release_year: 2025,
    country_code: "US",
    rating: "8.2",
    poster_url: poster("#123c55", "#101827", "#45c8c0"),
    is_demo: true,
    genres: [demoGenres[0], demoGenres[3]],
    backdrop_url: poster("#123c55", "#101827", "#45c8c0"),
    duration_minutes: 118,
    age_rating: "PG-13",
    trailers: [],
    viewing_options: [],
    seasons: [],
  },
  {
    id: 2,
    slug: "demo-moonlit-garden",
    kind: "series",
    title: "DEMO: The Moonlit Garden",
    original_title: "DEMO: The Moonlit Garden",
    synopsis:
      "A fictional test series about the curious secrets hidden in a quiet garden.",
    locale_used: "original",
    release_date: "2024-09-20",
    release_year: 2024,
    country_code: "JP",
    rating: "8.7",
    poster_url: poster("#352952", "#172536", "#f0acda"),
    is_demo: true,
    genres: [demoGenres[2], demoGenres[1]],
    backdrop_url: poster("#352952", "#172536", "#f0acda"),
    duration_minutes: null,
    age_rating: "TV-PG",
    trailers: [],
    viewing_options: [],
    seasons: [
      {
        number: 1,
        title: "DEMO: Season 1",
        episodes: [
          { number: 1, title: "A Little Wonder", release_date: "2024-09-20" },
          { number: 2, title: "The Garden Gate", release_date: "2024-09-27" },
        ],
      },
    ],
  },
  {
    id: 3,
    slug: "demo-paper-airships",
    kind: "animation",
    title: "DEMO: Paper Airships",
    original_title: "DEMO: Paper Airships",
    synopsis:
      "A fictional animated short about inventive friends building a flying machine.",
    locale_used: "original",
    release_date: "2023-04-15",
    release_year: 2023,
    country_code: "GB",
    rating: "7.9",
    poster_url: poster("#c26236", "#4b294f", "#ffcf74"),
    is_demo: true,
    genres: [demoGenres[4], demoGenres[0]],
    backdrop_url: poster("#c26236", "#4b294f", "#ffcf74"),
    duration_minutes: 92,
    age_rating: "PG",
    trailers: [],
    viewing_options: [],
    seasons: [],
  },
  {
    id: 4,
    slug: "demo-quiet-ocean",
    kind: "documentary",
    title: "DEMO: A Quiet Ocean",
    original_title: "DEMO: A Quiet Ocean",
    synopsis:
      "A fictional test documentary exploring imagined life beneath a distant ocean.",
    locale_used: "original",
    release_date: "2022-11-03",
    release_year: 2022,
    country_code: "NZ",
    rating: "8.4",
    poster_url: poster("#087e8b", "#17324d", "#8be0cf"),
    is_demo: true,
    genres: [demoGenres[5], demoGenres[0]],
    backdrop_url: poster("#087e8b", "#17324d", "#8be0cf"),
    duration_minutes: 76,
    age_rating: "G",
    trailers: [],
    viewing_options: [],
    seasons: [],
  },
  {
    id: 5,
    slug: "demo-city-of-clouds",
    kind: "anime",
    title: "DEMO: City of Clouds",
    original_title: "DEMO: City of Clouds",
    synopsis:
      "A fictional test anime about a lively city drifting above the clouds.",
    locale_used: "original",
    release_date: "2025-02-08",
    release_year: 2025,
    country_code: "JP",
    rating: "8.1",
    poster_url: poster("#4263a0", "#30264b", "#f2c879"),
    is_demo: true,
    genres: [demoGenres[2], demoGenres[4]],
    backdrop_url: poster("#4263a0", "#30264b", "#f2c879"),
    duration_minutes: 24,
    age_rating: "TV-PG",
    trailers: [],
    viewing_options: [],
    seasons: [],
  },
  {
    id: 6,
    slug: "demo-small-brave-things",
    kind: "movie",
    title: "DEMO: Small Brave Things",
    original_title: "DEMO: Small Brave Things",
    synopsis:
      "A fictional test drama about neighbors finding courage in everyday moments.",
    locale_used: "original",
    release_date: "2021-05-01",
    release_year: 2021,
    country_code: "CA",
    rating: "7.6",
    poster_url: poster("#7b4556", "#24243e", "#f0a879"),
    is_demo: true,
    genres: [demoGenres[1]],
    backdrop_url: poster("#7b4556", "#24243e", "#f0a879"),
    duration_minutes: 103,
    age_rating: "PG-13",
    trailers: [],
    viewing_options: [],
    seasons: [],
  },
];

export function getDemoGenres(): Genre[] {
  return demoGenres;
}

export function getDemoContent(slug: string): ContentDetail | undefined {
  return demoContents.find((item) => item.slug === slug);
}

export function getDemoContents(
  locale: Locale,
  params: Record<string, string | undefined>,
): PageResult<ContentCard> {
  const query = params.q?.toLocaleLowerCase();
  let items = demoContents.filter((item) => {
    if (params.type && item.kind !== params.type) return false;
    if (params.genre && !item.genres.some((genre) => genre.slug === params.genre)) {
      return false;
    }
    if (params.year && String(item.release_year) !== params.year) return false;
    if (query && !`${item.title} ${item.synopsis}`.toLocaleLowerCase().includes(query)) {
      return false;
    }
    if (params.featured === "true" && Number(item.rating) < 8) return false;
    if (params.premieres === "true" && (item.release_year ?? 0) < 2025) return false;
    return true;
  });

  if (params.sort === "rating") {
    items = [...items].sort((a, b) => Number(b.rating) - Number(a.rating));
  } else if (params.sort === "title") {
    items = [...items].sort((a, b) => a.title.localeCompare(b.title));
  } else {
    items = [...items].sort(
      (a, b) => (b.release_date ?? "").localeCompare(a.release_date ?? ""),
    );
  }

  const count = items.length;
  const pageSize = 12;
  const page = Math.max(1, Number(params.page) || 1);
  const start = (page - 1) * pageSize;
  const results: ContentCard[] = items.slice(start, start + pageSize).map((item) => ({
    id: item.id,
    slug: item.slug,
    kind: item.kind,
    title: item.title,
    original_title: item.original_title,
    synopsis: item.synopsis,
    locale_used: item.locale_used,
    release_date: item.release_date,
    release_year: item.release_year,
    country_code: item.country_code,
    rating: item.rating,
    poster_url: item.poster_url,
    is_demo: item.is_demo,
    genres: item.genres,
  }));
  return {
    count,
    next: start + pageSize < count ? String(page + 1) : null,
    previous: page > 1 && start < count ? String(page - 1) : null,
    results,
  };
}
