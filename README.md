# Django practice blog

A small blog built with Django. You write posts in the admin, keep drafts, and schedule posts for later.

This repository started in June 2020 as a place to practise Git, with a Django starter project in it. In 2026 I came back and turned that project into something that works.

## Who did what

| Part | Author |
|---|---|
| The starter project, 2020 | Purva Patel |
| The working blog, tests and CI, 2026 | [Harsh Patel](https://github.com/harshmasters07), working with Claude Code |

## Then and now

| | [2020](https://github.com/harshmasters07/django-practice-blog/tree/38bb778) | 2026 |
|---|---|---|
| Home page | Crashed with error 500: the blog app was not switched on, and the page looked for its template in the wrong folder | Lists the published posts |
| Posts | None | Drafts, scheduled posts, a page for each post |
| Names | A project called `june` in a repository called `testing` | The settings are in `config`, and the repository says what it is |
| Secret key | Written in the code | Read from the environment, with a throwaway key for local use |
| Generated files | `.pyc` files and an empty database in Git | Ignored |
| Tests | None | 19, run on every push |

## Run it

You need Python 3.10 or newer.

```bash
python -m venv .venv            # python3 on macOS and Linux
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # macOS and Linux
pip install -r requirements-dev.txt

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

If PowerShell says that running scripts is disabled, first run `Set-ExecutionPolicy -Scope Process RemoteSigned`.

The blog is at http://127.0.0.1:8000 and the admin at http://127.0.0.1:8000/admin/.

## Test it

```bash
pytest
```

The tests check that readers never see drafts or scheduled posts, that HTML in a post is shown as text and never runs, and that a post published in the admin appears on the blog.

## Limits

This is a practice project and has not been deployed. On a real server you would set `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0` and `DJANGO_ALLOWED_HOSTS`. You would also have to add three things that are missing here: a web server made for production, something that serves the style sheets, and HTTPS.
