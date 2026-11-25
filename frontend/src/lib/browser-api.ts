function apiBase() {
  const base =
    process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api";
  return base.replace(/\/$/, "");
}

export class ApiError extends Error {
  constructor(
    message: string,
    readonly status: number,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

export function isApiUnavailable(reason: unknown): boolean {
  return (
    reason instanceof TypeError ||
    (reason instanceof ApiError && reason.status >= 500)
  );
}

export async function csrfToken() {
  const response = await fetch(`${apiBase()}/v1/auth/csrf/`, {
    credentials: "include",
  });
  if (!response.ok) {
    throw new ApiError("Could not initialize a secure session.", response.status);
  }
  const result = (await response.json()) as { csrfToken: string };
  return result.csrfToken;
}

export async function browserApi<T>(
  path: string,
  options: RequestInit = {},
): Promise<T> {
  const method = (options.method ?? "GET").toUpperCase();
  const headers = new Headers(options.headers);
  if (method !== "GET" && method !== "HEAD" && method !== "OPTIONS") {
    headers.set("Content-Type", "application/json");
    headers.set("X-CSRFToken", await csrfToken());
  }
  const response = await fetch(`${apiBase()}/v1/${path}`, {
    ...options,
    headers,
    credentials: "include",
  });
  if (response.status === 204) return undefined as T;
  const body: unknown = await response.json().catch(() => null);
  if (!response.ok) {
    const message =
      typeof body === "object" &&
      body !== null &&
      "detail" in body &&
      typeof body.detail === "string"
        ? body.detail
        : JSON.stringify(body) || `Request failed (${response.status}).`;
    throw new ApiError(message, response.status);
  }
  return body as T;
}
