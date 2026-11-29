"""Builds Selenium WebDriver instances (Selenium Manager fetches the drivers)."""
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions


def build_driver(browser: str = "chrome", headless: bool = True):
    if browser == "chrome":
        options = ChromeOptions()
        if headless:
            options.add_argument("--headless=new")
        options.add_argument("--window-size=1280,900")
        options.add_argument("--no-sandbox")  # needed on most CI runners
        options.add_argument("--disable-dev-shm-usage")
        return webdriver.Chrome(options=options)

    if browser == "firefox":
        options = FirefoxOptions()
        if headless:
            options.add_argument("-headless")
        options.add_argument("--width=1280")
        options.add_argument("--height=900")
        return webdriver.Firefox(options=options)

    raise ValueError(f"Unsupported browser: {browser!r}")
