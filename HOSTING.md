# Hosting the site privately (Cloudflare Pages + Access)

Goal: read the site on your phone at `https://embedded-linux-road.pages.dev`, behind a login that only lets **your** email in. The source stays in a **private** GitHub repo. Cloudflare rebuilds the site automatically on every `git push`.

Total time: about 15 minutes, once. Everything here is on the free plans.

## 1. Connect the repo to Cloudflare Pages
1. Create a free account at <https://dash.cloudflare.com/sign-up> (or log in).
2. Go to **Workers & Pages → Create → Pages → Connect to Git**.
3. Authorise GitHub and pick **only** the `embedded-linux-road` repo.
4. Build settings:

| Setting | Value |
|---|---|
| Project name | `embedded-linux-road` (this becomes the URL) |
| Production branch | `main` |
| Framework preset | None |
| Build command | `pip install -r requirements.txt && mkdocs build` |
| Build output directory | `site` |
| Environment variable | `PYTHON_VERSION` = `3.12` |

5. Click **Save and Deploy**. The first build takes 1–2 minutes. Check that `https://embedded-linux-road.pages.dev` opens.

## 2. Put a login in front of it (Cloudflare Access)
1. In the dashboard, open **Zero Trust**. The first time, pick a team name and the **Free** plan. Cloudflare may ask for a payment card even for the free plan; it isn't charged.
2. Go to **Access → Applications → Add an application → Self-hosted**.
3. Application name: `Embedded Linux Road`. Domain: `embedded-linux-road.pages.dev`. Add a second domain entry `*.embedded-linux-road.pages.dev`, which covers preview builds.
4. Add a policy: **Action** Allow · **Include** → *Emails* → your email address.
5. Login method: **One-time PIN** (the default). Cloudflare emails you a code. No passwords to manage.
6. Save. Open the site in a private browser window: you should see the Cloudflare login page. Enter your email and the code, and you're in.

The session lasts 24 hours by default (you can change it under the application's settings). On your phone, add the site to your home screen so it behaves like an app.

## 3. Day-to-day
```bash
git add -A && git commit -m "Week 3 lessons" && git push
```
Cloudflare rebuilds within about 2 minutes. Claude commits and pushes when you ask it to.

## Going public later
1. On GitHub: **Settings → General → Change visibility → Public**.
2. In Zero Trust: delete the Access application, or change the policy to *Everyone*.
3. Optionally, also enable GitHub Pages, or keep Cloudflare.

`me/` (CV, tracker, journal, book) is git-ignored and never leaves your PC, whatever you choose.
