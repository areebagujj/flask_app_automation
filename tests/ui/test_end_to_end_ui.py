def test_full_blog_post_lifecycle(home_page, add_page, browser, live_server, data_file):
    """Add -> like -> edit -> delete, checking the JSON file at the end."""
    from tests.ui.pages import UpdatePostPage

    home_page.open().click_add()
    add_page.submit_post("E2E Author", "Lifecycle post", "first draft")
    home_page.wait_for_post("Lifecycle post")

    home_page.click_like("Lifecycle post")
    home_page.wait_for_likes("Lifecycle post", 1)

    home_page.click_update("Lifecycle post")
    new_id = data_file.read()[-1]["id"]
    UpdatePostPage(browser, live_server.url, new_id).submit_post(
        "E2E Author", "Lifecycle post v2", "final draft"
    )
    home_page.wait_for_post("Lifecycle post v2")
    assert home_page.likes("Lifecycle post v2") == 1

    home_page.click_delete("Lifecycle post v2")
    home_page.wait_for_no_post("Lifecycle post v2")
    assert [p["title"] for p in data_file.read()] == ["First Post", "Second Post"]
