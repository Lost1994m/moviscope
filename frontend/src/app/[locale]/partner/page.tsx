import { notFound } from "next/navigation";

import { PartnerPanel } from "@/components/partner-panel";
import { SiteFooter } from "@/components/site-footer";
import { SiteHeader } from "@/components/site-header";
import { isLocale, messages } from "@/i18n/messages";

export async function generateMetadata({
  params,
}: {
  params: Promise<{ locale: string }>;
}) {
  const { locale } = await params;
  return isLocale(locale) ? { title: messages[locale].partnerPortal } : {};
}

export default async function PartnerPage({
  params,
}: {
  params: Promise<{ locale: string }>;
}) {
  const { locale } = await params;
  if (!isLocale(locale)) notFound();
  return (
    <>
      <SiteHeader locale={locale} />
      <main className="page-container">
        <PartnerPanel locale={locale} />
      </main>
      <SiteFooter locale={locale} />
    </>
  );
}
