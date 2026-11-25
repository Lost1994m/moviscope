import type { Metadata } from "next";
import { notFound } from "next/navigation";

import { ContentDetailPage } from "@/components/content-detail-page";
import { getContent } from "@/lib/api";
import { isLocale, messages } from "@/i18n/messages";

export async function generateMetadata({
  params,
}: {
  params: Promise<{ locale: string; slug: string }>;
}): Promise<Metadata> {
  const { locale, slug } = await params;
  if (!isLocale(locale)) return {};
  try {
    const content = await getContent(locale, slug);
    return {
      title: content.title,
      description: content.synopsis || messages[locale].discoverCopy,
      alternates: { canonical: `/${locale}/series/${slug}` },
      openGraph: {
        type: "website",
        siteName: "MOVISCOPE",
        title: content.title,
        description: content.synopsis || messages[locale].discoverCopy,
        url: `/${locale}/series/${slug}`,
      },
    };
  } catch (error) {
    if (error instanceof Error && error.message.includes("(404)")) return {};
    throw error;
  }
}

export default async function SeriesPage({
  params,
}: {
  params: Promise<{ locale: string; slug: string }>;
}) {
  const { locale, slug } = await params;
  if (!isLocale(locale)) notFound();
  return <ContentDetailPage locale={locale} slug={slug} kind="series" />;
}
