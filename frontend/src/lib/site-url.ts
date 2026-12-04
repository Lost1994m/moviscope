export function getSiteOrigin(): string {
  const configured = process.env.NEXT_PUBLIC_SITE_URL?.trim();
  if (
    configured &&
    (() => {
      try {
        const url = new URL(configured);
        return url.protocol === "https:" &&
          url.hostname !== "localhost" &&
          url.hostname !== "127.0.0.1" &&
          !url.hostname.endsWith(".vercel.app");
      } catch {
        return false;
      }
    })()
  ) {
    return new URL(configured).origin;
  }

  return "https://moviscope.uz";
}
