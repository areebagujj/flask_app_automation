# JSON Blog Test Automation (pytest + Selenium + Page Object Model)

Automated unit and UI tests for **flask-blog** by nafifrahman
(https://github.com/nafifrahman/flask-blog): a Flask blog whose only datastore is
`blog_posts.json`. The app is copied unchanged into `webapp/`; this repo adds the tests.
(The upstream repo has no licence file; it is used here unmodified for coursework only.)

## Run
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest -m unit                      # no browser
pytest -m ui                        # headless Chrome
pytest -m ui --browser firefox      # headless Firefox
pytest -m ui --headed               # watch it
```
Failed UI tests save screenshots to `reports/screenshots/`.

## How the JSON "database" is isolated
`tests/conftest.py` has an autouse fixture that points `app.BLOG_POSTS_FILE` at a fresh
temp file seeded with two posts for every test. `webapp/blog_posts.json` is never modified,
and tests assert directly on the JSON file contents via the `data_file` fixture.

## Findings (documented as strict xfail tests)
1. No server-side validation: empty/missing fields are saved (only HTML5 `required` guards the forms).
2. Delete (and like) are plain GET links: any `<a>`/`<img>` can trigger them.
Strict xfail means the test turns red once the app is fixed, telling you to remove the marker.

## Layout
- `webapp/` application under test (unchanged)
- `tests/conftest.py` JSON isolation, seed data, CLI options
- `tests/unit/` storage helpers and routes (Flask test client)
- `tests/ui/pages/` Page Objects; `tests/ui/test_*.py` Selenium tests
- `.github/workflows/ci.yml` GitHub Actions
