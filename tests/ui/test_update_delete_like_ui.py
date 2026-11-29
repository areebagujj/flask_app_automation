import pytest

from tests.ui.pages import UpdatePostPage


def test_update_form_is_prefilled_and_saves_changes(
    home_page, browser, live_server, data_file
):
    home_page.open().click_update("First Post")
    form = UpdatePostPage(browser, live_server.url, 1)
    assert form.values() == {"author": "John Doe", "title": "First Post",
                             "content": "This is my first post."}

    form.submit_post("Johnny", "Edited title", "Edited body")

    home_page.wait_for_post("Edited title")
    assert "First Post" not in home_page.titles()
    assert home_page.author_line("Edited title") == "Written by Johnny"
    assert data_file.read()[0]["title"] == "Edited title"


def test_update_keeps_the_like_counter(home_page, browser, live_server):
    home_page.open().click_update("Second Post")
    UpdatePostPage(browser, live_server.url, 2).submit_post("Jane", "Renamed", "Same")

    home_page.wait_for_post("Renamed")
    assert home_page.likes("Renamed") == 1


def test_update_blocks_clearing_the_title(browser, live_server):
    form = UpdatePostPage(browser, live_server.url, 1).open()
    form.fill("John Doe", "", "content")
    form.submit()

    assert form.field_is_missing(form.TITLE)


def test_update_unknown_post_shows_not_found(browser, live_server):
    page = UpdatePostPage(browser, live_server.url, 999).open()

    assert "Post not found" in page.body_text()


def test_delete_removes_post_from_page_and_json(home_page, data_file):
    home_page.open().click_delete("First Post")

    home_page.wait_for_no_post("First Post")
    assert home_page.titles() == ["Second Post"]
    assert [p["id"] for p in data_file.read()] == [2]


@pytest.mark.parametrize("clicks", [1, 3])
def test_like_increments_and_persists(home_page, data_file, clicks):
    home_page.open()
    expected = 0
    for _ in range(clicks):
        home_page.click_like("First Post")
        expected += 1
        home_page.wait_for_likes("First Post", expected)

    home_page.open()  # reload: the value must come from the JSON file
    assert home_page.likes("First Post") == clicks
    assert data_file.read()[0]["likes"] == clicks
