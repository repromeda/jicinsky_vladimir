# jicinskyvladimir.cz

Personal site of Mgr. Vladimir Jicinsky (psychologist, coach). Static, Czech, no build.

## Files

- `index.html` - the live page. Single file: inline CSS, Google Fonts (Source Serif 4). Head has canonical, OG tags and JSON-LD (ProfessionalService + Person); keep them in sync with the page text (services, contact, address).
- `img/portrait.webp` - hero portrait (720x960, the largest original we have).
- `og-image.jpg` - 1200x630 share image for LinkedIn/FB (portrait + name). After changing it, re-scrape in LinkedIn Post Inspector / FB Sharing Debugger.
- `robots.txt`, `sitemap.xml` - bump `lastmod` when the content changes.
- `404.html` - without it Pages serves the homepage with 200 for any URL (soft 404s).
- `_redirects` - `/index-2` (old variant, deleted 2026-12-02, in git history) -> `/` 301.
- No LinkedIn profile yet: add it as `sameAs` in the JSON-LD Person when it exists.
- Google Search Console: not set up yet (planned after the SEO pass).

## Owner and workflow

- Repo `repromeda/jicinsky_vladimir` (owner: repromeda). The owner edits via GitHub web upload ("Add files via upload" commits).
- Martin pushes as madbotcz (has push). `~/work/personal` includeIf sets the madbotcz ssh key, so plain `git push` works. Plain `gh` / `ssh -T` are mkicks (read-only here), use `ghp`.
- `git pull` before editing, the owner commits on GitHub too.

## Deploy (Cloudflare Pages)

- Project `jicinsky-vladimir` in the owner's Cloudflare account (Martin = Administrator, via the personal cloudflare MCP).
- Git-connected: push to `main` = production deploy (~1 min), other branches = preview URLs. No build command, serves the repo root.
- So EVERY file in the repo is public, this one included (`/AGENTS.md`). No secrets or private notes here.

## DNS

- At Regzone (registrar's DNS); only the owner has the login.
- `www` CNAME -> `jicinsky-vladimir.pages.dev` (custom domain active in Pages).
- Bare `jicinskyvladimir.cz` has no record and doesn't resolve. Open issue. Fix: redirect at Regzone, or move the zone to Cloudflare and add the bare domain to Pages.
- Mail is Google Workspace (MX `1 smtp.google.com`) + 2 google-site-verification TXT. Copy them first if DNS ever moves.
