from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.common.by import By

from .base_page import BasePage


class HomePage(BasePage):
    path = "/"

    ADD_LINK = (By.LINK_TEXT, "Add New Post")
    CARDS = (By.CSS_SELECTOR, "div.post")
    CARD_TITLE = (By.CSS_SELECTOR, "h2")
    CARD_AUTHOR = (By.CSS_SELECTOR, "p:nth-of-type(1)")
    CARD_CONTENT = (By.CSS_SELECTOR, "p:nth-of-type(2)")
    CARD_LIKES = (By.CSS_SELECTOR, "p:nth-of-type(3)")
    UPDATE_LINK = (By.LINK_TEXT, "Update")
    DELETE_LINK = (By.LINK_TEXT, "Delete")
    LIKE_LINK = (By.LINK_TEXT, "Like")

    # -- reading ------------------------------------------------------------
    def titles(self):
        return [c.find_element(*self.CARD_TITLE).text
                for c in self.driver.find_elements(*self.CARDS)]

    def _find_card(self, title):
        for card in self.driver.find_elements(*self.CARDS):
            if card.find_element(*self.CARD_TITLE).text == title:
                return card
        return None

    def _card(self, title):
        card = self._find_card(title)
        if card is None:
            raise NoSuchElementException(f"No post titled {title!r} on the page")
        return card

    def wait_for_post(self, title):
        self.wait.until(lambda _d: self._find_card(title) is not None)

    def wait_for_no_post(self, title):
        self.wait.until(lambda _d: self._find_card(title) is None)

    def author_line(self, title):
        return self._card(title).find_element(*self.CARD_AUTHOR).text

    def content(self, title):
        return self._card(title).find_element(*self.CARD_CONTENT).text

    def likes(self, title):
        text = self._card(title).find_element(*self.CARD_LIKES).text  # "Likes: 3"
        return int(text.split(":")[1])

    def wait_for_likes(self, title, expected):
        self.wait.until(lambda _d: self.likes(title) == expected)

    # -- actions --------------------------------------------------------------
    def click_add(self):
        self._click(self.ADD_LINK)

    def click_update(self, title):
        self._card(title).find_element(*self.UPDATE_LINK).click()

    def click_delete(self, title):
        self._card(title).find_element(*self.DELETE_LINK).click()

    def click_like(self, title):
        self._card(title).find_element(*self.LIKE_LINK).click()


class PostFormPage(BasePage):
    """The add and update forms share the same three fields."""

    AUTHOR = (By.ID, "author")
    TITLE = (By.ID, "title")
    CONTENT = (By.ID, "content")
    SUBMIT = (By.CSS_SELECTOR, "form input[type='submit']")

    def fill(self, author, title, content):
        self._type(self.AUTHOR, author)
        self._type(self.TITLE, title)
        self._type(self.CONTENT, content)
        return self

    def submit(self):
        self._click(self.SUBMIT)

    def submit_post(self, author, title, content):
        self.fill(author, title, content).submit()

    def values(self):
        return {
            "author": self._visible(self.AUTHOR).get_attribute("value"),
            "title": self._visible(self.TITLE).get_attribute("value"),
            "content": self._visible(self.CONTENT).get_attribute("value"),
        }


class AddPostPage(PostFormPage):
    path = "/add"


class UpdatePostPage(PostFormPage):
    def __init__(self, driver, base_url, post_id, timeout=10):
        super().__init__(driver, base_url, timeout)
        self.path = f"/update/{post_id}"
