# jicinskyvladimir.cz

Personal site of Mgr. Vladimir Jicinsky (psychologist, coach). Static, Czech, tiny Python build (stdlib only).

## Build and preview

- Sources in `src/`, shared blocks in `partials/` (header, footer, side-contact, logos, cta-band). Pages pull them with `<!-- include NAME -->`.
- `python3 build.py` -> `public/` (gitignored, wiped each run). It also marks the current header nav link (`aria-current`) and glues words of 1-3 letters to the next word with `&nbsp;` (text only; skips tags, head, script, style, textarea, pre, select). `*.md` files are not copied. Other files (images, css, js) are hard-linked, not copied: one copy on disk, so an edit in `src/` shows in `public/` without a rebuild (unless the editor saves by replacing the file). HTML still needs a rebuild.
- Local preview: `python3 build.py && wrangler pages dev public` (clean URLs like on Pages). Rebuild after each change.
- Tests: `python3 -m unittest discover tests` (build unit tests + checks on the built site: internal links and anchors, `?tema=` values vs form options, one h1, JSON-LD parses, form only on /o-mne, nav marking).

## Pages

- `/` (`src/index.html`) - front door only: h1 is the small label "Psycholog a kouč v Brně" (for search), the big slogan above the claim is a `p.hero-title`; hero + two doors (Pro jednotlivce light blue, Pro firmy dark blue) + contact row. JSON-LD ProfessionalService + Person (`#person`).
- `/pro-firmy`, `/pro-jednotlivce` - audience pages, 3 columns: left sticky topic nav + page claim and contact pinned to the bottom; per service the text and numbered steps in the middle, "Pro koho" / "Co získáte" boxes right. /pro-firmy has the client logo strip under the intro. A service gets its own page once it has ~600+ words.
- `/o-mne` - O mně, logo strip ("Reference"), contact section with the form (only place with the form). All CTAs link to `/o-mne?tema=<option text>#kontakt`; site.js preselects the topic. Old `/#kontakt` and `/#o-mne` links are forwarded by site.js.
- `src/style.css`, `src/site.js` shared by all pages. Header nav lives once in `partials/header.html`. Footer (`partials/footer.html`) carries the contacts on every page: name + "více o mně", phone, email, address linked to Google Maps (same link as the address in the /o-mne contact). Homepage service tiles: five equal widths, max two lines, font scales with the tile (`.doors` is a size container); check "Řešení konfliktů v týmech" after any change there.
- Keep head meta, JSON-LD and sitemap in sync with page text (services, contact, address).
- `src/img/portrait-hero.webp` (homepage desktop), `portrait-hero-m.webp` (homepage <=860px), `portrait-about.webp` (/o-mne) - the portrait with the curvy shape baked in, transparent background (rendered from portrait.webp with headless Chrome and the old CSS border-radius). CSS only adds the drop shadow.
- `src/img/portrait.webp` - original rectangle, used by JSON-LD; source for the shaped ones (600x800, ~33 kB; shown at most 300px wide, mirrored 2026-12-09 so he faces into the page; the og images keep the original direction because the photo is on their left).
- `src/img/logos/` - client logos, shown 30px high: keep each file small (raster ~90px high, heavy SVGs rasterized, e.g. msk); `SOURCES.md` there lists where each came from. Show them only with Vladimír's consent.
- `src/og-*.jpg` - 1200x630 share images (portrait + name + lines, last line "Brno · osobně i online" after a 16px gap; Pillow + Liberation Serif, regular 32px lines 46px apart, ink #444141; generator not in the repo). After changing, re-scrape in LinkedIn Post Inspector / FB Sharing Debugger.
- `src/robots.txt`, `src/sitemap.xml` - bump `lastmod` when the content changes.
- `src/404.html` - without it Pages serves the homepage with 200 for any URL (soft 404s).
- `src/_redirects` - `/index-2` (old variant, deleted 2026-12-02, in git history) -> `/` 301.
- `sameAs` on the ProfessionalService (homepage JSON-LD): Google Business Profile (`kgmid=/g/11_1376nlc`). No LinkedIn yet: add it as `sameAs` on the Person when it exists.
- Google Search Console: URL-prefix property https://www.jicinskyvladimir.cz/ (Martin, 2026-12-15), verified by the `google-site-verification` meta tag in `src/index.html`. Do not remove the tag until the property is verified another way (plan: Domain property via TXT once DNS is in Cloudflare). Google Business Profile created 2026-12-15. Seznam Webmaster (now at reporter.seznam.cz/wm): verified by the `seznam-wmt` meta tag next to it, same rule: keep it.

## Owner and workflow

- Repo `repromeda/jicinsky_vladimir` (owner: repromeda). The owner used to edit via GitHub web upload; since the build step, edit files in `src/` (uploading a finished HTML to the repo root does nothing).
- Martin pushes as madbotcz (has push). `~/work/personal` includeIf sets the madbotcz ssh key, so plain `git push` works. Plain `gh` / `ssh -T` are mkicks (read-only here), use `ghp`.
- `git pull` before editing, the owner commits on GitHub too.

## Deploy (Cloudflare Pages)

- Project `jicinsky-vladimir` in the owner's Cloudflare account (Martin = Administrator, via the personal cloudflare MCP).
- Git-connected: push to `main` = production deploy (~1 min), other branches = preview URLs. Build command `python3 build.py`, output directory `public` (set via API 2026-12-09; before that no build, repo root served). The live site keeps the last `main` deploy until the next push to `main`.
- `functions/_middleware.js`: every `*.pages.dev` host (production alias and branch previews) asks for HTTP Basic auth, any username, password = Pages secret `PREVIEW_PASSWORD` (set for production and preview, value known to Martin). Keeps the duplicate off Google. Locally `.dev.vars` (gitignored). The custom domain is not affected.
- Only `public/` is served, so AGENTS.md and docs/ are not public. Still no secrets in the repo (it can be made public).

## DNS

- At Regzone (registrar's DNS); only the owner has the login.
- `www` CNAME -> `jicinsky-vladimir.pages.dev` (custom domain active in Pages).
- Bare `jicinskyvladimir.cz` has no record and doesn't resolve. Fix in progress (2026-12-15): zone `jicinskyvladimir.cz` created in the owner's Cloudflare account (pending), records copied (MX, 2 TXT, www CNAME proxied) + proxied AAAA `100::` on the bare domain and a Single Redirect 301 bare -> `https://www.jicinskyvladimir.cz` + path, query kept. Waiting for Tereza (Regzone login): 1) turn off DNSSEC (DS is live at the .cz registry), wait ~2 h, 2) NS -> `carmelo.ns.cloudflare.com`, `hazel.ns.cloudflare.com`. After activation: check web + mail, turn DNSSEC on in Cloudflare and send her the DS record.
- Mail is Google Workspace (MX `1 smtp.google.com`) + 2 google-site-verification TXT. Copy them first if DNS ever moves.
