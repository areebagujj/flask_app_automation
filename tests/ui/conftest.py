"""Selenium fixtures: live server, browser, page objects, screenshots on failure."""
import re
import threading
from pathlib import Path

import pytest
from selenium.common.exceptions import WebDriverException
from werkzeug.serving import make_server

from tests.ui.driver_factory import build_driver
from tests.ui.pages import AddPostPage, HomePage

SCREENSHOT_DIR = Path("reports") / "screenshots"


class LiveServer:
    """Runs the Flask app on a free local port in a background thread."""

    def __init__(self, app):
        self._server = make_server("127.0.0.1", 0, app, threaded=True)
        self.url = f"http://127.0.0.1:{self._server.server_port}"
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)

    def start(self):
        self._thread.start()

    def stop(self):
        self._server.shutdown()
        self._thread.join(timeout=5)


@pytest.fixture
def live_server(flask_app):
    server = LiveServer(flask_app)
    server.start()
    yield server
    server.stop()


@pytest.fixture(scope="session")
def _driver(request):
    driver = build_driver(
        request.config.getoption("--browser"),
        headless=not request.config.getoption("--headed"),
    )
    driver.implicitly_wait(0)  # explicit waits only
    yield driver
    driver.quit()


def _reset_browser(driver):
    for action in (lambda: driver.switch_to.alert.dismiss(), driver.delete_all_cookies):
        try:
            action()
        except WebDriverException:
            pass


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    setattr(item, f"rep_{call.when}", outcome.get_result())


@pytest.fixture
def browser(_driver, request):
    """One shared browser per session, cleaned between tests."""
    yield _driver
    report = getattr(request.node, "rep_call", None)
    if report is not None and report.failed:
        SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
        name = re.sub(r"[^\w.-]+", "_", request.node.name)
        _driver.save_screenshot(str(SCREENSHOT_DIR / f"{name}.png"))
    _reset_browser(_driver)


@pytest.fixture
def home_page(browser, live_server):
    return HomePage(browser, live_server.url)


@pytest.fixture
def add_page(browser, live_server):
    return AddPostPage(browser, live_server.url)
