# Orbital Notebook — Project 3 personal blog

A small, public personal blog built with Django. The design is retro-futurist:
warm paper-coloured dispatch cards, a deep-space navy hero, an orange striped
sun, orbit rings and retro display typography. The author is **p1nutter**.

- **Django project:** `Blog`
- **Django app:** `blogs`
- **Model:** `BlogPost` (`title`, `text`, `date_added`, `owner`)
- **Demo author:** p1nutter (login name `p1nutter`), with a second account
  `kai` for the ownership demonstration and `admin` for the Django admin site

> **中文复现说明：** 如何分别以游客、p1nutter、Kai、admin 登录、发帖、编辑和验证
> 越权拒绝，以及动画和自测结果，见
> [权限自测与复现说明](docs/权限自测与复现说明.md)。

## Experiment report and submission

- **Final report (PDF):** [实验报告：Django 个人博客](实验报告_Django个人博客_游鸿华.pdf)
- **Report source:** [`report/main.tex`](report/main.tex) with the screenshots it
  uses in [`report/figs/`](report/figs/); [`report_overleaf.zip`](report_overleaf.zip)
  is ready to upload to Overleaf.
- **Self-test records:** [`docs/verification/`](docs/verification/) holds the
  archived results of the permission run, the motion run and the final
  author edit/reload/restore run. The human-readable version with every
  expected message is [`docs/权限自测与复现说明.md`](docs/权限自测与复现说明.md).

In the report, all regular text and every section/subsection heading are
black. Red is reserved for selective highlights of the key mechanisms in the
student's own implementation: the ownership check, the separate create/edit
paths, the critical lines of code and the main verification results. The
template's cover, section names, quoted requirements, grading page and
references remain black.

## Screenshots from the running site

All screenshots in [`docs/screenshots/`](docs/screenshots/) were captured from
this Django app running locally in Chrome (1440 px desktop, 390 px mobile) on
20 Dec 2026.

**Public homepage** — p1nutter's introduction, two dated posts newest first,
and the author about panel:

![Homepage on desktop](docs/screenshots/01-home-desktop.png)

**Scroll motion caught mid-flight** — at about a quarter of a second after the
second section enters, the first two dispatch modules have already slid in
from the right while the third is just arriving:

![Homepage dispatch modules sliding in from the right](docs/screenshots/11-home-cards-sliding-in.png)

| Author's own post (Edit link visible) | Another signed-in user's view (read-only) |
| --- | --- |
| ![p1nutter viewing their own post](docs/screenshots/04-post-detail-author.png) | ![Kai viewing p1nutter's post without an Edit link](docs/screenshots/05-post-detail-other-user.png) |

**Refused request** — Kai opens `/posts/1/edit/` directly and gets HTTP 403:

![403 Transmission refused page for Kai](docs/screenshots/06-edit-refused-403.png)

More views: [mobile homepage](docs/screenshots/02-home-mobile.png),
[guest post detail](docs/screenshots/03-post-detail-guest.png),
[new-post form](docs/screenshots/07-new-post.png),
[edit form preloaded with the existing post](docs/screenshots/08-edit-post.png),
[sign-in page with demo accounts expanded](docs/screenshots/09-login-demo-accounts.png),
[mobile sign-in page](docs/screenshots/10-login-mobile.png).

## What it does

| Visitor / action | Result |
| --- | --- |
| Guest opens the homepage | Reads p1nutter's introduction and every post, newest first, with title and date |
| Guest opens a post | Reads the full post text, without signing in |
| Guest tries to add or edit a post | Redirected to the sign-in page |
| Signed-in user publishes a post | A new `BlogPost` is saved with `owner = request.user` |
| Author edits their own post | The same record is updated in place; no duplicate is created |
| A different signed-in user tries to edit it | HTTP 403 with a “Transmission refused” page; nothing is changed, even on POST |
| Signed-in user visits `/admin/` | Available to staff accounts; the superuser can manage every post and user |

The homepage and detail pages only render an Edit link for the post's owner.
The server-side check runs in the edit view **before** any form is validated
or saved, so forging a POST request does not bypass the rule. Staff status does
not bypass it either: on the public edit route only `post.owner` may edit.
Superusers can still manage records through the separate `/admin/` interface.

## Motion and progressive enhancement

The site uses no animation library and no Node build step. The motion layer is
a small stylesheet plus one vanilla script:

- `blogs/static/blogs/css/motion.css` — CSS transitions/keyframes and a
  `prefers-reduced-motion` calm mode.
- `blogs/static/blogs/js/motion.js` — marks the page as JS-capable, observes
  reveal points with `IntersectionObserver`, drives the top reading-progress
  rail, and restores the page if motion cannot start.

What you can see on the homepage:

1. **On load** the author intro rises line by line, the planet scene enters,
   and then the orbit drawing drifts slowly.
2. **Scrolling to the second section** (“Latest transmissions”) reveals the
   three modules in sequence. The two dispatch cards and the invite card
   slide in **from the right** with a slight settling rotation; each starts
   about 118 ms after the previous one.
3. **Further down**, the author panel floats up, the portrait settles, topic
   tags pop in one by one, and the decorative orbit rings rotate.
4. A thin orange-to-yellow-to-teal **reading-progress rail** grows across the
   top as you scroll. Inner pages (post, compose, sign-in, 403) have their own
   staggered entrance, and browsers supporting cross-document View
   Transitions get a soft 0.28 s page change.
5. With `prefers-reduced-motion: reduce`, all content is immediately visible
   with no sliding or looping motion. Without JavaScript, nothing stays
   hidden: a safety rule removes JS-only hiding if the motion script does not
   start. Printing also shows all content.

The reveal layer is deliberately enhancement-only: the text, forms and
permission rules work exactly the same when animations are disabled.

## Local setup

Requires **Python 3.12 or newer** (Django 6.1 requires it). The repository has
no Node build step and no database setup beyond `migrate`.

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Open <http://127.0.0.1:8000/>.

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

`seed_demo` is idempotent: it creates the demo accounts if missing, resets
their local demo passwords, and creates p1nutter's two starter posts only when
they do not exist. It upgrades the older `mina` demo login to `p1nutter` on an
existing local demo database. It never overwrites existing post content.
Re-running it is safe, and you can also add posts through the admin site.

## Demo accounts (local only)

| Login name | Password | Display name | Role |
| --- | --- | --- | --- |
| `p1nutter` | `orbital-demo-2026` | p1nutter | Author / owner of the two starter posts; may publish and edit their own posts |
| `kai` | `orbital-demo-2026` | Kai Chen | Second ordinary member; may publish and edit his own posts, refused when editing p1nutter's posts |
| `admin` | `orbital-admin-2026` | Site Admin | Superuser for `/admin/`; on the public blog the owner rule still applies |

The sign-in page has a collapsible “Demo accounts for this local build”
reminder. These passwords are for local marking only; set a real secret key
and change the credentials before any public deployment. New visitors can
also create an ordinary account at `/accounts/signup/`; that account can
publish and edit its own posts but cannot edit p1nutter's.

## Suggested marking walkthrough

1. Open <http://127.0.0.1:8000/> in a private window, signed out. Note
   p1nutter's new introduction, two dated posts newest-first, and that
   clicking a title opens the full text.
2. Scroll down slowly from the top: the hero enters on load, then the three
   dispatch modules in “Latest transmissions” arrive from the right one by one.
   Continue to the about panel to see the floating panel and rotating rings.
3. Visit `/posts/new/` or `/posts/1/edit/` while signed out → redirected to sign in.
4. Sign in as `p1nutter` → “New post” → publish a post. The new dispatch appears
   first on the homepage, dated today. Open it and click “Edit this post”.
5. Change its title and/or text and save. You return to the same post URL
   (same ID) with its new title/text and unchanged author and creation date.
   Refresh the page to confirm persistence; the homepage still has one copy.
6. Sign out, then sign in as `kai`. Open p1nutter's post: there is no Edit link,
   only “Read-only for you”. Going directly to `/posts/<id>/edit/` returns the
   custom **403 Transmission refused** page. A forged POST is refused too and
   the record stays unchanged. Kai can still publish and edit his own posts.
7. Optional: `/admin/` → sign in as `admin` to see and edit all `BlogPost`
   records. `seed_demo` creates two posts there. Visit `/posts/1/edit/` as the
   superuser on the public site and you still get 403 — admin is not an author.

For exact steps, expected messages, screenshots and how to reset the demo,
see the [Chinese reproduction guide](docs/权限自测与复现说明.md).

## Run the checks

```powershell
.\.venv\Scripts\python.exe manage.py test blogs -v 2
```

The 29-test Django suite covers public reading, the dated newest-first list,
the p1nutter persona, sign-in requirements, publishing with server-assigned
ownership, preloaded edit forms, in-place updates, refusal of another account
on both GET and POST, form validation, owner-only Edit links, signup/logout,
and the admin. In addition, the December 2026 self-test exercised the running
site in real Chrome (42 permission-flow checks and 21 motion checks); the
record and repeat steps are in the Chinese guide. Those browser checks do not
add any runtime dependency to the project.

## Configuration

The defaults are ready for local marking (SQLite `db.sqlite3`, DEBUG on, a
development-only secret key). For another environment set:

- `DJANGO_SECRET_KEY` — a long random string
- `DJANGO_DEBUG=0` — for production

Static files are served by Django's development server and from
`blogs/static/blogs/` (`css/style.css`, `css/motion.css`, `js/motion.js`,
bundled `.woff2` fonts and generated textures). No CDN is required at runtime.

## Project layout

```
Blog/
├─ manage.py
├─ requirements.txt
├─ 实验报告_Django个人博客_游鸿华.pdf   # final report (red highlights key implementation only)
├─ report_overleaf.zip               # Overleaf-ready LaTeX source + figures
├─ report/
│  ├─ main.tex                       # complete XeLaTeX report source
│  └─ figs/                          # report-sized screenshots
├─ docs/
│  ├─ 权限自测与复现说明.md   # Chinese self-test record + demo walkthrough
│  ├─ verification/           # archived JSON results of the real browser runs
│  └─ screenshots/            # captures of the working site
├─ Blog/                      # settings, root URLconf, WSGI/ASGI
└─ blogs/
   ├─ models.py               # BlogPost
   ├─ forms.py                # NewPostForm, EditPostForm, auth forms
   ├─ views.py                # home, detail, new, edit + ownership check, auth views
   ├─ urls.py
   ├─ admin.py
   ├─ persona.py              # p1nutter's intro / topics shown on the homepage
   ├─ context_processors.py
   ├─ management/commands/seed_demo.py
   ├─ migrations/0001_initial.py
   ├─ templates/blogs/        # base, home, post detail/new/edit, login, signup, 403
   ├─ static/blogs/           # css (style + motion), js/motion.js, fonts, textures, favicon
   └─ tests.py
```
