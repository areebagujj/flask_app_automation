def test_home_lists_seeded_posts(home_page):
    home_page.open()

    assert home_page.heading() == "Welcome to My Flask Blog!"
    home_page.wait_for_post("First Post")
    assert home_page.titles() == ["First Post", "Second Post"]
    assert home_page.author_line("First Post") == "Written by John Doe"
    assert home_page.content("Second Post") == "This is another post."
    assert home_page.likes("First Post") == 0
    assert home_page.likes("Second Post") == 1


def test_home_with_no_posts_shows_only_the_add_link(home_page, data_file):
    data_file.write([])

    home_page.open()

    assert home_page.heading() == "Welcome to My Flask Blog!"
    assert home_page.titles() == []


def test_add_link_opens_the_form_and_back_link_returns(home_page, add_page):
    home_page.open().click_add()

    assert add_page.heading() == "Add a New Blog Post"
    add_page.go_back_home()
    assert home_page.heading() == "Welcome to My Flask Blog!"
