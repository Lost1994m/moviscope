"use client";

import Link from "next/link";
import { FormEvent, useEffect, useState } from "react";

import { ApiError, browserApi, isApiUnavailable } from "@/lib/browser-api";
import type { ContentCard } from "@/lib/api";
import { messages, type Locale } from "@/i18n/messages";

type UserInfo = { authenticated: boolean; id?: number; email?: string };

export function AccountPanel({ locale }: { locale: Locale }) {
  const copy = messages[locale];
  const [user, setUser] = useState<UserInfo | null>(null);
  const [favorites, setFavorites] = useState<ContentCard[]>([]);
  const [mode, setMode] = useState<"login" | "register">("login");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function loadAccount() {
    try {
      const current = await browserApi<UserInfo>("auth/me/");
      if (!current.authenticated || !current.email) {
        setUser(null);
        setFavorites([]);
        setError("");
        return;
      }
      setUser({ ...current, id: current.id, email: current.email });
      setFavorites(await browserApi<ContentCard[]>(`favorites/?locale=${locale}`));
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
    void loadAccount();
    // Load the current session once when the account page is opened.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setError("");
    const form = event.currentTarget;
    const fields = new FormData(form);
    const endpoint = mode === "login" ? "auth/login/" : "auth/register/";
    try {
      await browserApi<UserInfo>(endpoint, {
        method: "POST",
        body: JSON.stringify({
          email: fields.get("email"),
          password: fields.get("password"),
        }),
      });
      await loadAccount();
      form.reset();
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Request failed.");
    } finally {
      setBusy(false);
    }
  }

  async function signOut() {
    try {
      await browserApi("auth/logout/", { method: "POST" });
      setUser(null);
      setFavorites([]);
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Request failed.");
    }
  }

  async function removeFavorite(slug: string) {
    try {
      await browserApi(`favorites/?slug=${encodeURIComponent(slug)}`, {
        method: "DELETE",
      });
      setFavorites((items) => items.filter((item) => item.slug !== slug));
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Request failed.");
    }
  }

  async function deleteAccount() {
    if (!window.confirm(copy.confirmDelete)) {
      return;
    }
    try {
      await browserApi("auth/me/", { method: "DELETE" });
      setUser(null);
      setFavorites([]);
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Request failed.");
    }
  }

  if (!user) {
    return (
      <section className="account-card">
        <div className="account-tabs">
          <button
            type="button"
            className={mode === "login" ? "active" : ""}
            onClick={() => setMode("login")}
          >
            {copy.signIn}
          </button>
          <button
            type="button"
            className={mode === "register" ? "active" : ""}
            onClick={() => setMode("register")}
          >
            {copy.register}
          </button>
        </div>
        <form className="account-form" onSubmit={submit}>
          <label>
            {copy.email}
            <input autoComplete="email" name="email" required type="email" />
          </label>
          <label>
            {copy.password}
            <input
              autoComplete={mode === "login" ? "current-password" : "new-password"}
              minLength={10}
              name="password"
              required
              type="password"
            />
          </label>
          {error && <p className="form-error" role="alert">{error}</p>}
          <button className="primary-button" disabled={busy} type="submit">
            {busy ? "…" : mode === "login" ? copy.signIn : copy.createAccount}
          </button>
        </form>
      </section>
    );
  }

  return (
    <section className="account-dashboard">
      <div className="dashboard-heading">
        <div>
          <p className="eyebrow">{copy.account}</p>
          <h2>{user.email}</h2>
        </div>
        <button className="secondary-button" onClick={signOut} type="button">
          {copy.logout}
        </button>
        <button className="danger-button" onClick={deleteAccount} type="button">
          {copy.deleteAccount}
        </button>
      </div>
      {error && <p className="form-error" role="alert">{error}</p>}
      <h3>{copy.favoritesTitle}</h3>
      {favorites.length ? (
        <div className="content-grid">
          {favorites.map((item) => (
            <article key={item.id} className="account-favorite">
              <Link href={`/${locale}/${item.kind === "series" ? "series" : "movie"}/${item.slug}`}>
                {item.title}
              </Link>
              <button type="button" onClick={() => removeFavorite(item.slug)}>
                {copy.removeFavorite}
              </button>
            </article>
          ))}
        </div>
      ) : (
        <p className="empty-note">{copy.noResultsHint}</p>
      )}
    </section>
  );
}
