"""Route-level tests using Flask's test client; the JSON file is the oracle."""
import pytest


# --------------------------------------------------------------------- index
def test_index_lists_all_posts(client):
    html = client.get("/").get_data(as_text=True)
    assert "First Post" in html and "Second Post" in html
    assert "Written by John Doe" in html
    assert "Likes: 1" in html


def test_index_with_no_posts_still_renders(client, data_file):
    data_file.write([])
    response = client.get("/")
    assert response.status_code == 200
    assert 'class="post"' not in response.get_data(as_text=True)


def test_index_escapes_html_in_posts(client, data_file):
    data_file.write([{"id": 1, "author": "a", "title": "<script>alert(1)</script>",
                      "content": "<b>x</b>", "likes": 0}])
    html = client.get("/").get_data(as_text=True)
    assert "<script>alert(1)</script>" not in html
    assert "&lt;script&gt;" in html


def test_index_fails_loudly_on_corrupt_data_file(client, data_file):
    data_file.write_raw("{broken")
    with pytest.raises(Exception):  # TESTING=True propagates the JSON error
        client.get("/")


# ----------------------------------------------------------------------- add
def test_add_form_loads(client):
    response = client.get("/add")
    assert response.status_code == 200
    assert 'name="title"' in response.get_data(as_text=True)


def test_add_creates_post_with_next_id_and_zero_likes(client, data_file):
    response = client.post("/add", data={"author": "Cy", "title": "T", "content": "C"})
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")
    assert data_file.read()[-1] == {"id": 3, "author": "Cy", "title": "T",
                                    "content": "C", "likes": 0}


def test_add_first_post_gets_id_1_when_file_is_missing(client, data_file):
    data_file.delete()
    client.post("/add", data={"author": "a", "title": "t", "content": "c"})
    assert [p["id"] for p in data_file.read()] == [1]


def test_add_uses_max_id_plus_one_even_with_gaps(client, data_file):
    data_file.write([{"id": 5, "author": "a", "title": "t", "content": "c", "likes": 0}])
    client.post("/add", data={"author": "a", "title": "t2", "content": "c2"})
    assert [p["id"] for p in data_file.read()] == [5, 6]


@pytest.mark.parametrize(
    "title", ["x", "T" * 500, "Ünïcödé ✓ 用户", "<b>bold</b>", "Tom & Jerry"],
    ids=["1-char", "500-chars", "unicode", "html", "ampersand"],
)
def test_add_boundary_titles_round_trip(client, data_file, title):
    client.post("/add", data={"author": "a", "title": title, "content": "c"})
    assert data_file.read()[-1]["title"] == title


@pytest.mark.xfail(strict=True, reason="FINDING: no server-side validation; only the "
                                       "HTML5 'required' attribute guards the form")
@pytest.mark.parametrize(
    "form", [{"author": "a", "title": "", "content": "c"}, {}],
    ids=["empty-title", "no-fields"],
)
def test_add_rejects_invalid_form_server_side(client, data_file, form):
    client.post("/add", data=form)
    assert len(data_file.read()) == 2  # nothing new should have been stored


# -------------------------------------------------------------------- update
def test_update_form_is_prefilled(client):
    html = client.get("/update/1").get_data(as_text=True)
    assert 'value="First Post"' in html
    assert "This is my first post." in html


def test_update_changes_fields_but_keeps_id_and_likes(client, data_file):
    response = client.post("/update/2", data={"author": "New", "title": "Changed",
                                              "content": "Body"})
    assert response.status_code == 302
    assert data_file.read()[1] == {"id": 2, "author": "New", "title": "Changed",
                                   "content": "Body", "likes": 1}


def test_update_only_touches_the_target_post(client, data_file):
    client.post("/update/2", data={"author": "n", "title": "n", "content": "n"})
    assert data_file.read()[0]["title"] == "First Post"


@pytest.mark.parametrize("method", ["get", "post"])
def test_update_unknown_post_is_404(client, method):
    response = getattr(client, method)("/update/999")
    assert response.status_code == 404
    assert b"Post not found" in response.data


# -------------------------------------------------------------------- delete
def test_delete_removes_only_the_target_post(client, data_file):
    response = client.get("/delete/1")
    assert response.status_code == 302
    assert [p["id"] for p in data_file.read()] == [2]


def test_delete_last_remaining_posts_leaves_empty_list(client, data_file):
    client.get("/delete/1")
    client.get("/delete/2")
    assert data_file.read() == []


def test_delete_unknown_post_changes_nothing(client, data_file):
    assert client.get("/delete/999").status_code == 302
    assert len(data_file.read()) == 2


@pytest.mark.xfail(strict=True, reason="FINDING: delete is triggered by a plain GET "
                                       "link, so any <img>/<a> can delete a post")
def test_delete_should_not_be_allowed_via_get(client):
    assert client.get("/delete/1").status_code == 405


# ---------------------------------------------------------------------- like
def test_like_increments_counter(client, data_file):
    client.get("/like/1")
    client.get("/like/1")
    assert data_file.read()[0]["likes"] == 2


def test_like_only_affects_target_post(client, data_file):
    client.get("/like/1")
    assert data_file.read()[1]["likes"] == 1


def test_like_unknown_post_changes_nothing(client, data_file):
    before = data_file.read()
    assert client.get("/like/999").status_code == 302
    assert data_file.read() == before


# ------------------------------------------------------------------- routing
@pytest.mark.parametrize("path", ["/nope", "/update/abc", "/like/", "/delete/1.5"])
def test_unknown_routes_are_404(client, path):
    assert client.get(path).status_code == 404


def test_add_rejects_put(client):
    assert client.put("/add").status_code == 405
