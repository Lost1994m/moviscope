import { notFound } from "next/navigation";

import { AccountPanel } from "@/components/account-panel";
import { SiteFooter } from "@/components/site-footer";
import { SiteHeader } from "@/components/site-header";
import { isLocale, messages } from "@/i18n/messages";

export async function generateMetadata({
  params,
}: {
  params: Promise<{ locale: string }>;
}) {
  const { locale } = await params;
  return isLocale(locale) ? { title: messages[locale].account } : {};
}

export default async function AccountPage({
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
        <div className="page-title"><h1>{messages[locale].account}</h1></div>
        <AccountPanel locale={locale} />
      </main>
      <SiteFooter locale={locale} />
    </>
  );
}
