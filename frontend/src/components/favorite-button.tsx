"use client";

import { useState } from "react";
import Link from "next/link";

import { ApiError, browserApi } from "@/lib/browser-api";
import { messages, type Locale } from "@/i18n/messages";

export function FavoriteButton({
  locale,
  slug,
}: {
  locale: Locale;
  slug: string;
}) {
  const copy = messages[locale];
  const [saved, setSaved] = useState(false);
  const [error, setError] = useState("");
  const [loginRequired, setLoginRequired] = useState(false);
  const [busy, setBusy] = useState(false);

  async function toggle() {
    setBusy(true);
    setError("");
    setLoginRequired(false);
    try {
      await browserApi(
        saved
          ? `favorites/?slug=${encodeURIComponent(slug)}`
          : "favorites/",
        {
          method: saved ? "DELETE" : "POST",
          ...(saved ? {} : { body: JSON.stringify({ content_slug: slug }) }),
        },
      );
      setSaved((value) => !value);
    } catch (reason) {
      if (reason instanceof ApiError && reason.status === 403) {
        setLoginRequired(true);
      } else {
        setError(reason instanceof Error ? reason.message : "Request failed.");
      }
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="favorite-action">
      <button className="secondary-button" disabled={busy} onClick={toggle} type="button">
        {saved ? copy.removeFavorite : copy.addFavorite}
      </button>
      {error && <span className="form-error" role="alert">{error}</span>}
      {loginRequired && (
        <Link className="favorite-login" href={`/${locale}/account`}>
          {copy.signInToSave}
        </Link>
      )}
    </div>
  );
}
