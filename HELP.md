# Free Resume Site on GitHub Pages

GitHub Pages hosts static sites for free. For a personal site you get
`https://<username>.github.io`, with no build step and no server to maintain:
push HTML/CSS to a repository and GitHub serves it.

## 1. What you need

- A GitHub account.
- `git` installed locally (`git --version`).
- This folder, which already contains the page.

## 2. Create the repository

The repository name controls the URL. For the short root address it must be
**exactly** `<username>.github.io`, using your GitHub username in lowercase.

1. Go to <https://github.com/new>.
2. Name it `<username>.github.io` (for example `aliba.github.io`).
3. Set visibility to **Public**. Pages on private repositories require a paid
   plan.
4. Do **not** add a README, `.gitignore`, or license — this folder already has
   content and an initial commit is easier without one.
5. Click **Create repository**.

If you name it anything else, the site is published as a *project* site at
`https://<username>.github.io/<repo-name>/` instead. That still works, but the
URL is longer and all asset paths must stay relative (they already are here).

## 3. Connect this folder and push

Run these from this directory, replacing `USERNAME`:

```bash
git config user.name  "Your Name"
git config user.email "you@example.com"

git remote add origin https://github.com/Ali-Bakhtiari-Research/Ali-Bakhtiari-Research.github.io.git
git branch -M main
git add .
git commit -m "Initial resume page"
git push -u origin main
```

Use the SSH remote (`git@github.com:USERNAME/USERNAME.github.io.git`) instead if
you have SSH keys set up.

If you accidentally initialised the GitHub repo with a README, either delete it
or run `git pull --rebase origin main` before pushing.

## 4. Turn on Pages

For a `<username>.github.io` repository GitHub usually publishes automatically
from `main`. To set or confirm it:

1. Open the repository on GitHub.
2. **Settings → Pages**.
3. Under **Build and deployment**, set **Source** to **Deploy from a branch**.
4. Choose branch **main** and folder **/ (root)**, then **Save**.
5. Wait for the deployment to finish (usually 30–90 seconds; the first run can
   take a couple of minutes). The green banner shows the live URL.

Open `https://USERNAME.github.io`. If it 404s, give it a minute, then re-check
the branch and folder in Settings.

## 5. Editing the page

Everything visible lives in these files:

| File | Purpose |
| --- | --- |
| `index.html` | Content and structure: hero, about, research, publications, education, teaching, skills, contact |
| `style.css` | Theme variables, gradient cards, responsive layout, reveal animations, print/PDF styling |
| `script.js` | Dark/light toggle, mobile menu, sticky-header state, scroll reveals |
| `favicon.svg` | Gradient "AB" monogram shown in the browser tab |
| `assets/Ali-Bakhtiari-CV.pdf` | The downloadable CV behind both "Download CV" buttons |
| `.nojekyll` | Tells GitHub to serve files as-is instead of running Jekyll |

The design is adapted from the portfolio at <https://mr-holy.github.io/>: a
sticky navigation bar, a gradient hero with a glass profile card, stat tiles,
rounded cards with soft shadows, skill badges, a timeline, and a dark mode.
The original is a React/Tailwind single-page app; this version reproduces the
same look with plain HTML, CSS, and about 80 lines of JavaScript, so there is
nothing to compile and GitHub Pages can serve it directly.

The content was populated from `Ali-Bakhtiari-CV.pdf`. Keep `index.html` in
sync when the CV changes: it currently contains your contact email, degrees,
thesis, publications, manuscripts in preparation, teaching, skills, courses,
languages, and awards. Dates are plain text, so write them in whatever format
you prefer.

**The CV PDF is published.** GitHub Pages serves every file in the repository,
so `assets/Ali-Bakhtiari-CV.pdf` is publicly downloadable at
`https://USERNAME.github.io/assets/Ali-Bakhtiari-CV.pdf` even if no page links
to it. These files are generated from the CV, so delete the `assets/` folder
and the two `Download CV` links if you would rather not publish it. Never put
anything private (phone numbers, referee contacts, unpublished data) in this
repository.

Fonts come from Google Fonts (Inter). They load over the network; if that is
blocked, the page falls back to the system font stack and still works. No
analytics, cookies, or external scripts are used, so no cookie banner is
needed.

To publish an edit:

```bash
git add .
git commit -m "Update resume"
git push
```

Pages rebuilds automatically, typically within a minute. A hard refresh
(Ctrl/Cmd+Shift+R) clears a stale copy from the browser cache.

## 6. Preview locally first

Serving over HTTP matches production better than opening the file directly:

```bash
python3 -m http.server 8000
```

Then visit <http://localhost:8000>. Stop the server with Ctrl+C.

The page also has a **Print / Save as PDF** button; in the browser's print
dialog choose *Save as PDF* to get a clean one-column resume, since the
stylesheet has dedicated print rules.

## 7. Optional: custom domain

Buying a domain is the only paid part; hosting stays free.

1. In **Settings → Pages → Custom domain**, enter `example.com` and save. This
   creates a `CNAME` file in the repository — keep it.
2. At your DNS provider, point the apex domain at GitHub Pages:
   - `A` records for `@`: `185.199.108.153`, `185.199.109.153`,
     `185.199.110.153`, `185.199.111.153`.
   - Optional `AAAA` records: `2606:50c0:8000::153`, `2606:50c0:8001::153`,
     `2606:50c0:8002::153`, `2606:50c0:8003::153`.
   - `CNAME` record for `www` pointing to `USERNAME.github.io`.
3. Wait for DNS propagation (minutes to a few hours), then tick
   **Enforce HTTPS**.

Current records are listed in
<https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site>.

## 8. Troubleshooting

- **404 at the root URL** — repository is not named `<username>.github.io`, the
  published branch/folder is wrong, or `index.html` is not at the repository
  root. Check **Settings → Pages** and the **Actions** tab.
- **Old content after pushing** — the build is still running, or the browser
  cached it. Check the latest deployment, then hard-refresh.
- **Broken CSS/links in a project site** — asset paths must be relative
  (`style.css`, not `/style.css`) when the site lives under `/<repo>/`. Paths
  here are already relative.
- **Underscore files or folders missing** — Jekyll ignores them by default;
  `.nojekyll` is present, so this should not happen.
- **Pages not offered for a private repo** — free plans only publish from
  public repositories.
- **Files with different capitalisation** — GitHub's Linux runners are
  case-sensitive; `Style.css` and `style.css` are different files.

## 9. Limits worth knowing

- Published site size: 1 GB.
- Soft bandwidth limit: 100 GB per month.
- Soft limit of 10 builds per hour.
- Static content only: no server-side code, no database. Client-side
  JavaScript, forms via third-party services, and embeds all work.
