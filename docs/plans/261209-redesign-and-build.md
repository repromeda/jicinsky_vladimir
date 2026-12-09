# Redesign and build step Implementation Plan

-- claude opus 5.5, 2026-12-09

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Turn the approved `/draft/*` spike into the real site (front-door homepage, 3-column audience pages, new `/o-mne`) with shared blocks kept once in `partials/` and assembled by a stdlib Python build into `public/`.

**Architecture:** Sources move to `src/`, shared HTML blocks to `partials/`. `build.py` copies `src/` to `public/`, replaces `<!-- include NAME -->` in `*.html` and marks the current header nav link. Cloudflare Pages runs `python3 build.py` and serves `public/`.

**Tech Stack:** static HTML/CSS/vanilla JS, Python 3 stdlib (build + `unittest`), Cloudflare Pages, `wrangler pages dev` locally.

**Spec:** `docs/specs/261209-redesign-and-build.md`

## Global Constraints

- No dependencies: build and tests use the Python stdlib only.
- Texts are Vladimír's: copy them verbatim from the current pages / `draft/*.html`; Czech typography as in the source (– in ranges, „ “ quotes). Exception already agreed: step text after the bold step name starts with a capital letter.
- Visual reference = `draft/*.html` + `draft/draft.css` as they are at plan time (served at http://localhost:8788/draft/ while wrangler runs from the repo root).
- Colours/fonts only from the `:root` variables in `style.css`. Firm door: `--a800` bg, `--a700` hover, white text.
- Todo notes stay `<aside class="todo" hidden>` (site.js shows them off www).
- Every page keeps canonical, OG and JSON-LD in sync with its text; `sitemap.xml` lastmod bumped for changed URLs.
- No attribution lines in commits. Commit messages: one line, plain.
- Cloudflare Pages settings and pushing to `main` only with Martin's explicit OK.

## Review Focus

1. A link left pointing at `/draft/...`, `/#kontakt`, `/#o-mne` or `/?tema=` (old homepage form) -> must point at `/o-mne#kontakt` / `/o-mne?tema=...#kontakt`. Test: `test_no_stale_links` (Task 3).
2. A `?tema=` value that is not exactly one of the form `<option>` texts -> topic silently not preselected. Test: `test_tema_values_match_options` (Task 3).
3. Old shared links to `/#kontakt` or `/#o-mne` land on a homepage without those anchors -> site.js forwards them to `/o-mne` + hash. Test: `test_homepage_forwards_old_anchors` (Task 3, checks the snippet exists).
4. Build output missing a file Pages needs (`_redirects`, `404.html`, `robots.txt`, `sitemap.xml`, images) or leaking repo files (`AGENTS.md`, `docs/`, `partials/`, `*.md`). Test: `test_public_contents` (Task 1).
5. Deploy order: once `main` has `src/` but Pages still serves the repo root (no build), the live site 404s. Handled in Task 4 (settings change before merge, preview checked first).

---

### Task 1: build.py with includes, nav marking and tests

**Files:**
- Create: `build.py`, `tests/test_build.py`, `.gitignore`

**Interfaces:**
- Produces: `nbsp(html: str) -> str` (called by `render` last),
  `render(html: str, partials: Path, url_path: str) -> str`, `build(src: Path = Path("src"), partials: Path = Path("partials"), out: Path = Path("public")) -> None`, CLI `python3 build.py` (= `build()` with defaults, prints `built N files -> public/`). Page URL path: `index.html` -> `/`, `x.html` -> `/x`.

- [ ] **Step 0: Commit the pending content first** (already done in the working tree, not yet committed): Osobní koučink section + homepage links/JSON-LD/form option, sitemap lastmod, „s jednotlivci, manažery nebo týmy“, mirrored `img/portrait.webp`, new text on `og-pro-jednotlivce.jpg`, the spec and this plan + `docs/index.md`. Message: `Osobní koučink on pro-jednotlivce, mirrored portrait, redesign spec and plan`.
- [ ] **Step 1: Write failing tests** in `tests/test_build.py` (unittest, temp dirs):
  - `test_include_replaced`: partial `a.html` = `<b>A</b>`; `render("x<!-- include a -->y", ...)` == `"x<b>A</b>y"`; also accepts `<!--include a-->`.
  - `test_missing_partial_fails`: `render("<!-- include nope -->", ...)` raises `SystemExit` whose message contains `nope`.
  - `test_nav_current`: header with `<ul class="nav-links" id="menu"><li><a href="/pro-firmy">` rendered for `/pro-firmy` gets `aria-current="page"` on that `<a>` only; a link with the same href outside `.nav-links` is untouched; `/` marks nothing (brand link is outside the list).
  - `test_nbsp_short_words`: `nbsp("<p>Jsem v Brně a pro firmy</p>")` == `"<p>Jsem v&nbsp;Brně a&nbsp;pro&nbsp;firmy</p>"` (word of 1-3 letters, Unicode-aware, followed by a plain space and another word; „Jsem“ has 4 letters so it stays). Untouched: tag names and attributes (`<a href="/o mne" class="a b">`), text inside `<head>`, `<script>`, `<style>`, `<textarea>`, `<pre>`; entities (`&amp; x` stays); a short word at the end of a block (`<li>Teva</li>`); a word right before a tag (`a <strong>x</strong>` -> `a&nbsp;<strong>x</strong>` is fine, the space is plain text). Idempotent: `nbsp(nbsp(x)) == nbsp(x)`.
  - `test_public_contents`: build a fake tree (`index.html`, `404.html`, `_redirects`, `img/x.webp`, `img/logos/SOURCES.md`) -> `public/` has the first four, no `*.md`; `public/` is wiped before each build (stale file gone).
- [ ] **Step 2: Run** `python3 -m unittest discover tests -v` -> FAIL (no module `build`).
- [ ] **Step 3: Implement `build.py`**: `nbsp` splits the document into tags and text with `re.split(r'(<[^>]+>)')`, tracks when it is inside head/script/style/textarea/pre, and in text replaces `(?<![\w&#;])(\w{1,3}) (?=[\w„(])` with `\1&nbsp;`; regex `<!--\s*include\s+([\w-]+)\s*-->`, one level (partials are not re-scanned); nav marking only inside the first `<ul class="nav-links"...>...</ul>`; copy with `shutil`, skip `*.md`; non-HTML copied byte for byte.
- [ ] **Step 4: Run tests** -> PASS. Add `.gitignore`: `public/`, `.wrangler/`, `.playwright-mcp/`.
- [ ] **Step 5: Commit** `Build script with partial includes`.

### Task 2: Move the site into src/ and port the new design

**Files:**
- Move (`git mv`): `index.html pro-firmy.html pro-jednotlivce.html 404.html style.css site.js img/ og-*.jpg robots.txt sitemap.xml _redirects` -> `src/`
- Move: `draft/logos/*` -> `src/img/logos/` (SOURCES.md included, build skips it)
- Create: `src/o-mne.html`, `partials/header.html`, `partials/footer.html`, `partials/side-contact.html`, `partials/logos.html`, `partials/cta-band.html`
- Modify: `src/index.html`, `src/pro-firmy.html`, `src/pro-jednotlivce.html`, `src/404.html` (header/footer -> includes), `src/style.css` (append draft.css rules, merged, overrides folded into the rules they override), `src/site.js` (append draft.js + old-anchor forward)
- Delete: `draft/`

**Interfaces:**
- Consumes: `build.py` (Task 1).
- Produces: partial names `header`, `footer`, `side-contact`, `logos`, `cta-band`; pages under `src/`; `public/` mirrors the draft pages at clean URLs `/`, `/pro-firmy`, `/pro-jednotlivce`, `/o-mne`.

- [ ] **Step 1: Partials** from `draft/*.html` with `/draft` prefixes removed: header (no `aria-current`, build adds it), footer (incl. both script tags), side-contact (label, phone, e-mail, address, CTA; the per-page `.side-claim` stays in the page right above the include), logos (strip with heading „Reprezentativní výběr společností, se kterými jsem spolupracoval“, img paths `/img/logos/...`, Witte without „Nejdek“), cta-band.
- [ ] **Step 2: Pages**: take body markup from `draft/index.html`, `draft/pro-firmy.html`, `draft/pro-jednotlivce.html`, `draft/o-mne.html`; keep each page's existing `<head>` (drop the draft `noindex`/`draft.css` lines). `o-mne` head: title `O mně · Mgr. Vladimír Jičínský, psycholog a kouč, Brno`, description from the first O mně paragraph (≤160 chars), canonical `/o-mne`, og image `og-image.jpg`, JSON-LD `ProfilePage` with `mainEntity` = Person `@id https://www.jicinskyvladimir.cz/#person` (same Person as on the homepage; give it that `@id` there too) + BreadcrumbList Úvod > O mně. Homepage JSON-LD unchanged apart from the `@id`.
- [ ] **Step 3: site.js**: section highlight from `draft/draft.js`; on `/` with hash `#kontakt` or `#o-mne` do `location.replace('/o-mne' + location.search + location.hash)`.
- [ ] **Step 4: sitemap**: add `/o-mne`, lastmod 2026-12-09 for all four pages.
- [ ] **Step 5: Build and look**: `python3 build.py && wrangler pages dev public --port 8789`; screenshots at 1440x900 and 390x844 of all four pages match the draft (photo mirrored file already in `img/`). Then `git rm -r draft`.
- [ ] **Step 6: Commit** `Front-door homepage, 3-column audience pages, /o-mne, shared partials`.

### Task 3: Site checks as tests

**Files:**
- Create: `tests/test_site.py` (builds `src/` into a temp dir once in `setUpClass`)

**Interfaces:**
- Consumes: `build()` (Task 1), the pages from Task 2.

- [ ] **Step 1: Write tests**:
  - `test_internal_links_resolve`: every `href`/`src` starting with `/` (ignore `//`) points to an existing file in the output (clean URL `/x` -> `x.html`, `/` -> `index.html`); every `#id` on the same or a linked page exists.
  - `test_no_stale_links`: no output HTML contains `/draft`, `href="/#kontakt"`, `href="/#o-mne"` or `href="/?tema=`.
  - `test_tema_values_match_options`: each `tema=` value (URL-decoded) in any page equals one `<option>` text of `#f-tema` in `o-mne.html`.
  - `test_one_h1_and_jsonld`: each page has exactly one `<h1>`, and every `application/ld+json` block parses with `json.loads`.
  - `test_form_only_on_o_mne`: `id="contact-form"` only in `o-mne.html`.
  - `test_homepage_forwards_old_anchors`: `site.js` contains `'/o-mne'` and `#kontakt`.
  - `test_nav_current_on_each_page`: `pro-firmy.html` has `aria-current="page"` on `/pro-firmy`, same for `/pro-jednotlivce`, `/o-mne`; `index.html` has none.
- [ ] **Step 2: Run** `python3 -m unittest discover tests -v` -> all PASS (fix pages, not tests, if one fails).
- [ ] **Step 3: Commit** `Site link and markup checks`.

### Task 4: Docs, preview, deploy settings

**Files:**
- Modify: `AGENTS.md` (Files section: src/, partials/, build.py, public/, tests; local preview command; "every file in public/ is public", repo root no longer served; header nav lives in `partials/header.html`), `docs/index.md` (plan row), sitemap already done.

- [ ] **Step 1: Update AGENTS.md**, keep it short.
- [ ] **Step 2: Ask Martin** for OK, then set the Pages project `jicinsky-vladimir` build command `python3 build.py`, output dir `public` (Cloudflare API via the personal MCP, or Martin in the dashboard).
- [ ] **Step 3: Push the branch** (`git push`, after Martin's OK) -> preview URL; check the four pages and `/neexistuje` (404) there; re-scrape not needed until main.
- [ ] **Step 4: Report** preview URL + remaining Vladimír items (logo consent, better logo files, his claim for /pro-jednotlivce). Merge to `main` only on Martin's go (rebase + fast-forward).
