# jicinskyvladimir.cz

Personal site of Mgr. Vladimir Jicinsky (psychologist, coach). Static, Czech, no build.

## Files

- `index.html` - homepage = front door: hero, two tiles (Pro jednotlivce / Pro firmy a organizace) linking to the audience pages, full "O mně", contact form (only here). Most text lives on the audience pages; client list on both homepage and /pro-firmy. "Brno" in title, description and dateline. Head has canonical, OG tags, JSON-LD (ProfessionalService + Person).
- `pro-firmy.html`, `pro-jednotlivce.html` - audience pages with the full service text (served as /pro-firmy, /pro-jednotlivce). Each has its own title, description, canonical, og image, JSON-LD (WebPage + BreadcrumbList + Service). CTAs link to `/?tema=<option text>#kontakt`; site.js preselects the form topic. A service gets its own page once it has ~600+ words.
- `style.css`, `site.js` - shared by all pages. Header nav is copied in each HTML file: change it in all three.
- `<aside class="todo" hidden>` - "Doplnit:" notes for the owner. site.js shows them on any host except www.jicinskyvladimir.cz (previews, localhost). Remove each one when its text is written.
- Keep head meta, JSON-LD and sitemap in sync with page text (services, contact, address).
- `img/portrait.webp` - hero portrait (720x960, the largest original we have).
- `og-image.jpg`, `og-pro-firmy.jpg`, `og-pro-jednotlivce.jpg` - 1200x630 share images for LinkedIn/FB (portrait + name + lines; generator kept outside the repo, Pillow + Liberation Serif). After changing it, re-scrape in LinkedIn Post Inspector / FB Sharing Debugger.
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
