/**
 * Server-side API base URL (route handlers / BFF proxy). SERVER ONLY.
 * The browser never calls the API directly any more — every call goes
 * through the same-origin BFF proxy (app/api/bff), which forwards to
 * this base with the Bearer token read from the HttpOnly cookie.
 * The public env var is reused: it already names the API for the
 * deployment (localhost:8000 in dev, the Render URL on Netlify).
 */

export function getApiBase(): string {
  return (
    process.env.API_BASE_URL ??
    process.env.NEXT_PUBLIC_API_BASE_URL ??
    "http://localhost:8000"
  );
}
