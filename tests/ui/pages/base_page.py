"""Behaviour and locators shared by every page object."""
from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class BasePage:
    path = "/"

    HEADING = (By.TAG_NAME, "h1")
    BACK_LINK = (By.LINK_TEXT, "Back to Home")

    def __init__(self, driver, base_url, timeout=10):
        self.driver = driver
        self.base_url = base_url.rstrip("/")
        self.wait = WebDriverWait(
            driver, timeout, ignored_exceptions=(StaleElementReferenceException,)
        )

    @property
    def url(self):
        return f"{self.base_url}{self.path}"

    def open(self):
        self.driver.get(self.url)
        return self

    def wait_for_url_contains(self, fragment):
        self.wait.until(EC.url_contains(fragment))

    def _visible(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator))

    def _click(self, locator):
        self.wait.until(EC.element_to_be_clickable(locator)).click()

    def _type(self, locator, text):
        element = self._visible(locator)
        element.clear()
        element.send_keys(text)

    def heading(self):
        return self._visible(self.HEADING).text

    def body_text(self):
        return self._visible((By.TAG_NAME, "body")).text

    def go_back_home(self):
        self._click(self.BACK_LINK)

    def field_is_missing(self, locator):
        """True if the browser's HTML5 validation flags the field as empty."""
        element = self._visible(locator)
        return self.driver.execute_script(
            "return arguments[0].validity.valueMissing;", element
        )
