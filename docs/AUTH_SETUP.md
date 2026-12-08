# CoroVision AI authentication setup

The app supports password sign-in with a unique username or email address.
Registration requires an email. Phone authentication is outside this project scope.

Google and GitHub sign-in use server-side OAuth authorization code flows. Create
OAuth clients yourself and set their IDs and secrets as backend environment
variables; never put a client secret in the frontend. A verified provider email
creates a researcher account. A social account is not automatically linked to
an existing password account with the same email. To link it, sign in with the
existing account and use **Profile and security → Connected accounts**.

## Local OAuth configuration

Set `FRONTEND_ORIGIN` and `OAUTH_REDIRECT_BASE` to the browser origin that
serves the app. For the documented Docker/combined production service, both
are `http://127.0.0.1:8000`; a separate Vite development server normally uses
`http://127.0.0.1:5173`. Register callback URLs for the origin actually in use:

- Google Docker callback: `http://127.0.0.1:8000/api/auth/oauth/google/callback`
- GitHub Docker callback: `http://127.0.0.1:8000/api/auth/oauth/github/callback`

For a separate Vite server, substitute `5173` in both the configured origins
and the registered callback URI.

Copy `backend/.env.example` to `backend/.env` and fill in the relevant values.
The backend loads this file when it starts, and `.gitignore` excludes it. Restart
the backend after editing the file. Do not paste client secrets into the chat,
frontend source, or Git. The buttons enable only when both credentials for a
provider are set.

Create a [Google OAuth web client](https://developers.google.com/identity/protocols/oauth2/web-server#creatingcred)
and a [GitHub OAuth app](https://docs.github.com/en/apps/oauth-apps/building-oauth-apps/creating-an-oauth-app).
Set `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `GITHUB_CLIENT_ID`, and
`GITHUB_CLIENT_SECRET` in `backend/.env`. Google uses `openid email profile`
scope. The GitHub OAuth app requests `user:email`.
The Vite development server proxies `/api` to the backend. For deployment, use
HTTPS and route `/api` to FastAPI.

The backend checks the OAuth `state` cookie, uses provider account IDs, requires
a verified email, and sends the browser a short-lived one-time ticket. The
frontend exchanges that ticket for its normal revocable app session; provider
tokens are not stored in the browser or database.

Production remains invitation-only by default. An owner may explicitly set
`GOOGLE_AUTO_PROVISION=1` to permit a verified Google identity to create only a
Viewer account. This does not grant administrator or researcher access, and is
not a substitute for organization-controlled invitation workflows.

## Password reset delivery

Set `SMTP_HOST`, `SMTP_PORT`, `SMTP_FROM`, and, if required, `SMTP_USERNAME` and
`SMTP_PASSWORD` to enable email codes. Port 587 uses STARTTLS; port 465 uses
implicit TLS. Example variable names are in `backend/.env.example`.

Reset codes have six digits, expire after ten minutes, allow at most five
attempts, and have per-account resend limits. A successful reset revokes all
existing sessions. The API does not return reset codes.

If email delivery is not configured, password recovery is unavailable;
the app does not pretend to send a message. Keep credentials in the environment
or a secret manager. Use a dedicated test account and provider sandbox to verify
delivery and redirects before exposing the app beyond local development.
## Password rules

One rule applies to sign-up, password reset and password change: 12 to 128 characters, starting with a capital letter, with at least one lowercase letter, one number and one special symbol (for example `! @ # $`). The sign-up and reset forms show a live checklist.

## Open sign-up and role requests

By default production stays invitation-only. Setting `CV_OPEN_SIGNUP=1` lets anyone create an account from the sign-up page. A new account is always a **Viewer**. Administrators receive an in-app notification for each new account.

A Viewer can ask for a different role from the profile page. The roles that can be requested are researcher, doctor, clinician and ML engineer; administrator and technician cannot be requested. Administrators are notified and see the request under Users in the administrator console, where they approve or decline it with a note. Approving changes the role; declining leaves it unchanged.

Use open sign-up only for demonstrations or a controlled pilot, and turn it off afterwards.

## Password reset flow

1. Enter the account email on the forgot-password page.
2. Enter the six-digit code. It is checked before anything else happens.
3. A panel then offers to choose a new password (the password rules apply) or to skip and sign in with the code.

Code limits are listed under "Password reset delivery". With `CV_RESET_CODE_TO_ADMINS=1` the code is also sent to administrators as an in-app notification, so a demonstration works when email is not configured. This lets administrators see reset codes. Leave it off outside a demonstration.

## Demonstration-only settings

| Variable | Default | Effect |
| :--- | :--- | :--- |
| `CV_OPEN_SIGNUP` | `0` | `1` allows open sign-up as a Viewer (see above). |
| `CV_RESET_CODE_TO_ADMINS` | `0` | `1` also sends password-reset codes to administrators as notifications. |
| `CV_MFA_EXEMPT_EMAILS` | empty | Comma-separated emails that skip the administrator authenticator code. Intended for a shared demo administrator only. Never list a real administrator. |

All three are passed through `compose.yaml` and are off by default. Remove them before any real deployment.

# Local prototype sign-in convenience

In the local prototype, **Remember me** is selected by default. When `CV_LOCAL_DEMO_SESSIONS=1` is set in the local backend `.env`, a remembered password login or social login lasts 30 days. Without that setting, sessions last eight hours. Sign out, password changes, account suspension, and session expiry still invalidate access.

On `localhost` and `127.0.0.1`, each account signed in with the remembered option is added to a browser-local account switcher. You can switch from the profile menu without entering its password again while its own session remains valid. Accounts must sign in once first. The switcher is hidden on other hosts and never stores passwords. Remove `CV_LOCAL_DEMO_SESSIONS=1` before deployment and avoid using the local account switcher on a shared browser.

The local demo setup creates accounts for `admin`, `doctor`, `clinician`, `researcher`, `ml_engineer`, `technician`, and `viewer`. Run `python3 seed_demo_accounts.py` from `backend` to add missing accounts without replacing existing passwords. Usernames and generated passwords are in the Git-ignored, owner-readable `backend/demo-credentials.json`. Sign in to each account once in the same browser to make all seven appear in the switcher.
