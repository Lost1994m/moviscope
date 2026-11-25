"use client";

import Link from "next/link";
import { FormEvent, useEffect, useState } from "react";

import type { ContentCard } from "@/lib/api";
import { ApiError, browserApi, isApiUnavailable } from "@/lib/browser-api";
import { messages, type Locale } from "@/i18n/messages";

type UserInfo = { authenticated: boolean; id?: number; email?: string };
type PartnerSite = {
  id: number;
  name: string;
  url: string;
  is_verified: boolean;
  is_active: boolean;
};
type Partner = {
  id: number;
  name: string;
  is_approved: boolean;
  active_links: number;
  pending_links: number;
  sites: PartnerSite[];
  subscriptions: { plan: string; status: string; ends_at: string | null }[];
};
type LinkSubmission = {
  id: number;
  site: string;
  content: string;
  status: string;
  rejection_reason: string;
};

export function PartnerPanel({ locale }: { locale: Locale }) {
  const copy = messages[locale];
  const [user, setUser] = useState<UserInfo | null>(null);
  const [partners, setPartners] = useState<Partner[]>([]);
  const [sites, setSites] = useState<PartnerSite[]>([]);
  const [contents, setContents] = useState<ContentCard[]>([]);
  const [links, setLinks] = useState<LinkSubmission[]>([]);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  async function load() {
    try {
      const current = await browserApi<UserInfo>("auth/me/");
      if (!current.authenticated || !current.email) {
        setUser(null);
        setPartners([]);
        setSites([]);
        setLinks([]);
        setError("");
        return;
      }
      setUser(current);
      const [partnerData, siteData, contentData, linkData] = await Promise.all([
        browserApi<Partner[]>("partner/me/"),
        browserApi<PartnerSite[]>("partner/sites/"),
        browserApi<{ results: ContentCard[] }>("contents/?locale=en&page=1"),
        browserApi<LinkSubmission[]>("partner/links/"),
      ]);
      setPartners(partnerData);
      setSites(siteData);
      setContents(contentData.results);
      setLinks(linkData);
      setError("");
    } catch (reason) {
      setUser(null);
      if (
        !(reason instanceof ApiError && reason.status === 403) &&
        !isApiUnavailable(reason)
      ) {
        setError(reason instanceof Error ? reason.message : "Request failed.");
      }
    }
  }

  useEffect(() => {
    void load();
    // Load the user's partner resources once when the dashboard is opened.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  async function postForm(
    event: FormEvent<HTMLFormElement>,
    endpoint: string,
    map: (form: FormData) => Record<string, unknown>,
  ) {
    event.preventDefault();
    setError("");
    setNotice("");
    const form = event.currentTarget;
    const formData = new FormData(form);
    try {
      await browserApi(endpoint, {
        method: "POST",
        body: JSON.stringify(map(formData)),
      });
      form.reset();
      setNotice(copy.pendingReview);
      await load();
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Request failed.");
    }
  }

  if (!user) {
    return (
      <section className="account-card">
        <h2>{copy.partnerPortal}</h2>
        <p>{copy.partnerLoginHint}</p>
        <Link className="primary-button" href={`/${locale}/account`}>
          {copy.signIn}
        </Link>
        {error && <p className="form-error" role="alert">{error}</p>}
      </section>
    );
  }

  if (partners.length === 0) {
    return (
      <section className="account-card">
        <h2>{copy.partnerPortal}</h2>
        <p>{user.email}</p>
        <form
          className="account-form"
          onSubmit={(event) =>
            postForm(event, "partner/me/", (form) => ({
              name: form.get("name"),
            }))
          }
        >
          <label>
            {copy.partnerName}
            <input maxLength={180} name="name" required />
          </label>
          <button className="primary-button" type="submit">{copy.register}</button>
        </form>
        {error && <p className="form-error" role="alert">{error}</p>}
        {notice && <p className="success-note">{notice}</p>}
      </section>
    );
  }

  const partner = partners[0];
  const verifiedSites = sites.filter((site) => site.is_verified && site.is_active);
  return (
    <div className="partner-dashboard">
      <section className="dashboard-heading">
        <div>
          <p className="eyebrow">{copy.partnerPortal}</p>
          <h1>{partner.name}</h1>
          <p>
            {partner.is_approved ? copy.verified : copy.pendingReview}
            {" · "}
            {partner.active_links} {copy.activeLinks}
            {" · "}
            {partner.pending_links} {copy.awaitingReview}
          </p>
        </div>
      </section>
      <section className="partner-panel-section">
        <h2>{copy.websiteName}</h2>
        <div className="partner-sites">
          {sites.map((site) => (
            <article key={site.id} className="partner-site-card">
              <strong>{site.name}</strong>
              <a href={site.url} target="_blank" rel="noopener noreferrer">
                {site.url}
              </a>
              <span>{site.is_verified ? copy.verified : copy.pendingReview}</span>
            </article>
          ))}
        </div>
        <form
          className="inline-form"
          onSubmit={(event) =>
            postForm(event, "partner/sites/", (form) => ({
              name: form.get("name"),
              url: form.get("url"),
            }))
          }
        >
          <label>
            {copy.websiteName}
            <input maxLength={180} name="name" required />
          </label>
          <label>
            {copy.websiteUrl}
            <input name="url" pattern="https://.+" required type="url" />
          </label>
          <button className="primary-button" type="submit">{copy.addWebsite}</button>
        </form>
      </section>

      <section className="partner-panel-section">
        <h2>{copy.submitLink}</h2>
        <form
          className="inline-form"
          onSubmit={(event) =>
            postForm(event, "partner/links/", (form) => ({
              site: Number(form.get("site")),
              content: Number(form.get("content")),
              destination_url: form.get("destination_url"),
              language: form.get("language"),
              quality: form.get("quality"),
            }))
          }
        >
          <label>
            {copy.chooseTitle}
            <select name="content" required defaultValue="">
              <option value="" disabled>{copy.chooseTitle}</option>
              {contents.map((content) => (
                <option key={content.id} value={content.id}>{content.title}</option>
              ))}
            </select>
          </label>
          <label>
            {copy.chooseWebsite}
            <select name="site" required defaultValue="">
              <option value="" disabled>{copy.chooseWebsite}</option>
              {verifiedSites.map((site) => (
                <option key={site.id} value={site.id}>{site.name}</option>
              ))}
            </select>
          </label>
          <label>
            {copy.websiteUrl}
            <input name="destination_url" pattern="https://.+" required type="url" />
          </label>
          <label>
            {copy.language}
            <select name="language" defaultValue={locale}>
              {Object.keys(messages).map((code) => (
                <option key={code} value={code}>{code.toUpperCase()}</option>
              ))}
            </select>
          </label>
          <label>
            {copy.qualityLabel}
            <input name="quality" maxLength={20} placeholder="HD" />
          </label>
          <button
            className="primary-button"
            disabled={!partner.is_approved || verifiedSites.length === 0}
            type="submit"
          >
            {copy.submitLink}
          </button>
        </form>
        <p className="external-warning">
          {copy.partnerReviewNotice}
        </p>
      </section>

      <section className="partner-panel-section">
        <h2>{copy.linkModeration}</h2>
        {links.length ? (
          <div className="table-scroll">
            <table>
              <thead>
                <tr><th>{copy.title}</th><th>{copy.websiteName}</th><th>{copy.statusLabel}</th><th>{copy.reasonLabel}</th></tr>
              </thead>
              <tbody>
                {links.map((link) => (
                  <tr key={link.id}>
                    <td>{link.content}</td>
                    <td>{link.site}</td>
                    <td>{link.status}</td>
                    <td>{link.rejection_reason || "—"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <p className="empty-note">{copy.noResultsHint}</p>
        )}
      </section>
      {error && <p className="form-error" role="alert">{error}</p>}
      {notice && <p className="success-note">{notice}</p>}
    </div>
  );
}
