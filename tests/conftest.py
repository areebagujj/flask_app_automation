"""Fixtures and options shared by the unit tests and the UI tests.

The app under test stores everything in a JSON file whose path is the module
constant ``BLOG_POSTS_FILE``. An autouse fixture points that constant at a
temporary file for every test, so the real ``webapp/blog_posts.json`` is never
touched and every test starts from the same two seed posts.
"""
import copy
import json

import pytest

import app as blog  # webapp/app.py, found through `pythonpath` in pytest.ini

SEED_POSTS = [
    {"id": 1, "author": "John Doe", "title": "First Post",
     "content": "This is my first post.", "likes": 0},
    {"id": 2, "author": "Jane Doe", "title": "Second Post",
     "content": "This is another post.", "likes": 1},
]


def pytest_addoption(parser):
    parser.addoption("--browser", action="store", default="chrome",
                     choices=("chrome", "firefox"),
                     help="Browser used by the Selenium UI tests (default: chrome).")
    parser.addoption("--headed", action="store_true", default=False,
                     help="Show the browser window instead of running headless.")


def pytest_collection_modifyitems(config, items):
    """Mark tests as unit/ui automatically from the folder they live in."""
    for item in items:
        parts = item.path.relative_to(config.rootpath).parts
        if "unit" in parts:
            item.add_marker(pytest.mark.unit)
        elif "ui" in parts:
            item.add_marker(pytest.mark.ui)


class DataFile:
    """The JSON 'database' of the current test."""

    def __init__(self, path):
        self.path = path

    def write(self, posts):
        self.path.write_text(json.dumps(posts, indent=4), encoding="utf-8")

    def write_raw(self, text):
        self.path.write_text(text, encoding="utf-8")

    def read(self):
        return json.loads(self.path.read_text(encoding="utf-8"))

    def delete(self):
        self.path.unlink(missing_ok=True)


@pytest.fixture(autouse=True)
def data_file(tmp_path, monkeypatch):
    path = tmp_path / "blog_posts.json"
    monkeypatch.setattr(blog, "BLOG_POSTS_FILE", str(path))
    data = DataFile(path)
    data.write(copy.deepcopy(SEED_POSTS))
    return data


@pytest.fixture
def flask_app(monkeypatch):
    monkeypatch.setitem(blog.app.config, "TESTING", True)
    return blog.app


@pytest.fixture
def client(flask_app):
    return flask_app.test_client()
