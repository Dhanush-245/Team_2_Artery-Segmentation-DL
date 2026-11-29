
export function apiUrl(path: string): string {
  if (!path) return "";
  if (path.startsWith("http://") || path.startsWith("https://") || path.startsWith("blob:") || path.startsWith("data:")) {
    return path;
  }
  const cleanPath = path.startsWith("/") ? path : `/${path}`;
  if (import.meta.env.DEV && typeof window !== "undefined") {
    const port = window.location.port;
    if (port && port !== "8000") {
      return `${window.location.protocol}//${window.location.hostname}:8000${cleanPath}`;
    }
  }
  return cleanPath;
}

/** Error carrying the HTTP status (0 when the request never completed). */
export class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) { super(message); this.status = status; }
}

/** Only a rejected credential should end a session; a dropped or failed request should not. */
export function sessionIsRejected(error: unknown): boolean {
  return error instanceof ApiError && (error.status === 401 || error.status === 403);
}

export async function request<T>(
  path: string, token?: string, body?: unknown, method = "GET",
): Promise<T> {
  const url = apiUrl(path);
  let response: Response;
  try {
    response = await fetch(url, {
      method,
      headers: {
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
        ...(body ? { "Content-Type": "application/json" } : {}),
      },
      body: body ? JSON.stringify(body) : undefined,
    });
  } catch (cause) {
    throw new ApiError(cause instanceof Error ? cause.message : "Network request failed", 0);
  }
  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    const detail = error.detail;
    const message = Array.isArray(detail)
      ? detail.map((item: { loc?: (string | number)[]; msg?: string }) => `${item.loc?.filter(part => part !== "body").join(" · ") || "Input"}: ${item.msg || "Invalid value"}`).join("; ")
      : typeof detail === "string" ? detail : `Request failed (${response.status})`;
    throw new ApiError(message, response.status);
  }
  const result = await response.json() as T;
  return result;
}

