import type { SidebarView } from "./components/watermelon/macos-sidebar";

/** One URL per workspace section. Query parameters (case_id, image_id, run_id) ride along unchanged. */
export const SECTION_PATHS: Record<SidebarView, string> = {
  overview: "/overview",
  cases: "/cases",
  uploads: "/uploads",
  analysis: "/analysis",
  reviews: "/reviews",
  models: "/models",
  xai: "/xai",
  reports: "/reports",
  account: "/account",
  admin: "/admin",
  permissions: "/admin/permissions",
  access: "/admin/access",
  audit: "/admin/audit",
  operations: "/admin/operations",
};

const PATH_SECTIONS = new Map(Object.entries(SECTION_PATHS).map(([view, path]) => [path, view as SidebarView]));

export const DEFAULT_SECTION: SidebarView = "overview";

export function sectionPath(view: SidebarView): string {
  return SECTION_PATHS[view];
}

/** Returns the section for a pathname, or null when the path is not a workspace section. */
export function sectionForPath(pathname: string): SidebarView | null {
  const normalized = pathname.length > 1 ? pathname.replace(/\/+$/, "") : pathname;
  return PATH_SECTIONS.get(normalized) ?? null;
}

/** Signed-out addresses: the sign-in page keeps its own URL instead of showing the workspace path. */
export const LOGIN_PATHS = { signIn: "/login", signUp: "/signup", reset: "/forgot-password" } as const;
const SIGN_UP_PATHS = new Set(["/signup", "/sign-up", "/register"]);
const RESET_PATHS = new Set(["/forgot-password", "/reset-password"]);
const SIGN_IN_PATHS = new Set(["/login", "/signin", "/sign-in"]);
export const isLoginPath = (pathname: string) => SIGN_UP_PATHS.has(pathname) || RESET_PATHS.has(pathname) || SIGN_IN_PATHS.has(pathname);
export const isSignUpPath = (pathname: string) => SIGN_UP_PATHS.has(pathname);
export const isResetPath = (pathname: string) => RESET_PATHS.has(pathname);

const RETURN_KEY = "corovision-return-to";
const RUN_PARAMS = ["case_id", "image_id", "run_id"];

/** Remember the workspace page a signed-out visitor asked for, and show /login instead. Returns the login search string. */
export function rememberRequestedPage(pathname: string, search: string): string {
  const requested = new URLSearchParams(search);
  try {
    if (sectionForPath(pathname)) sessionStorage.setItem(RETURN_KEY, pathname + search);
  } catch { /* storage unavailable: the visitor simply lands on the default page */ }
  RUN_PARAMS.forEach((key) => requested.delete(key));
  const rest = requested.toString();
  return rest ? `?${rest}` : "";
}

/** The page to open after signing in: the remembered one, else null. Consumed once. */
export function takeRequestedPage(): string | null {
  try {
    const value = sessionStorage.getItem(RETURN_KEY);
    sessionStorage.removeItem(RETURN_KEY);
    return value && value.startsWith("/") && sectionForPath(value.split("?")[0]) ? value : null;
  } catch { return null; }
}
