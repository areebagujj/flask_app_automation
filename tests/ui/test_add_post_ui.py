import pytest


def test_add_post_appears_on_home_and_is_saved_to_json(home_page, add_page, data_file):
    add_page.open().submit_post("Selenium Bot", "Automated post", "Written by a test")

    home_page.wait_for_post("Automated post")
    assert home_page.author_line("Automated post") == "Written by Selenium Bot"
    assert home_page.content("Automated post") == "Written by a test"
    assert home_page.likes("Automated post") == 0
    assert data_file.read()[-1] == {"id": 3, "author": "Selenium Bot",
                                    "title": "Automated post",
                                    "content": "Written by a test", "likes": 0}


@pytest.mark.parametrize(
    "title",
    ["x", "L" * 200, "<b>not bold</b>", "Ünïcödé ✓ title", "Tom & Jerry"],
    ids=["1-char", "200-chars", "html-is-escaped", "unicode", "ampersand"],
)
def test_add_post_with_boundary_titles(home_page, add_page, title):
    add_page.open().submit_post("Bot", title, "body")

    home_page.wait_for_post(title)  # shown literally, never interpreted as HTML


@pytest.mark.parametrize(
    ("author", "title", "content", "missing"),
    [("", "t", "c", "AUTHOR"), ("a", "", "c", "TITLE"), ("a", "t", "", "CONTENT")],
    ids=["no-author", "no-title", "no-content"],
)
def test_add_post_blocks_empty_fields(add_page, data_file, author, title, content, missing):
    add_page.open().fill(author, title, content)
    add_page.submit()

    assert add_page.field_is_missing(getattr(add_page, missing))
    assert add_page.driver.current_url.endswith("/add")
    assert len(data_file.read()) == 2  # nothing was saved
