"""Unit tests for the JSON persistence helpers in app.py."""
import json

import pytest

import app as blog


# --------------------------------------------------------------- load_posts
def test_load_posts_reads_seed_data(data_file):
    posts = blog.load_posts()
    assert [p["title"] for p in posts] == ["First Post", "Second Post"]


def test_load_posts_returns_empty_list_when_file_is_missing(data_file):
    data_file.delete()
    assert blog.load_posts() == []


def test_load_posts_handles_empty_json_list(data_file):
    data_file.write([])
    assert blog.load_posts() == []


@pytest.mark.parametrize("raw", ["", "{not json", "[1, 2,"], ids=["empty", "garbage", "truncated"])
def test_load_posts_raises_on_corrupt_file(data_file, raw):
    data_file.write_raw(raw)
    with pytest.raises(json.JSONDecodeError):
        blog.load_posts()


# --------------------------------------------------------------- save_posts
def test_save_then_load_round_trip(data_file):
    posts = [{"id": 7, "author": "Ünï", "title": "✓ 用户", "content": "x", "likes": 3}]
    blog.save_posts(posts)
    assert blog.load_posts() == posts


def test_save_posts_writes_pretty_json_file(data_file):
    blog.save_posts([{"id": 1, "author": "a", "title": "t", "content": "c", "likes": 0}])
    assert '\n        "id": 1' in data_file.path.read_text(encoding="utf-8")


def test_save_posts_overwrites_previous_content(data_file):
    blog.save_posts([])
    assert data_file.read() == []


# --------------------------------------------------------- fetch_post_by_id
def test_fetch_post_by_id_found():
    assert blog.fetch_post_by_id(2)["title"] == "Second Post"


@pytest.mark.parametrize("missing", [0, -1, 999])
def test_fetch_post_by_id_missing_returns_none(missing):
    assert blog.fetch_post_by_id(missing) is None


def test_fetch_post_by_id_is_type_strict():
    assert blog.fetch_post_by_id("1") is None  # ids are ints in the JSON file
