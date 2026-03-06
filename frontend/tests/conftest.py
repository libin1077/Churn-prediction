import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.firefox.service import Service as FirefoxService
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.firefox import GeckoDriverManager


# -----------------------------
# Browser selection
# -----------------------------
@pytest.fixture(scope="session")
def browser_type(request):
    return request.config.getoption("--browser").lower()


# -----------------------------
# Unified driver fixture (FIXED)
# -----------------------------

@pytest.fixture
def driver(browser_type):

    if browser_type == "chrome":

        chrome_driver_path = r"C:\Users\libin\.wdm\drivers\chromedriver\win64\145.0.7632.117\chromedriver-win32\chromedriver.exe"

        options = webdriver.ChromeOptions()
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")

        driver = webdriver.Chrome(
            service=ChromeService(chrome_driver_path),
            options=options
        )

    else:
        raise Exception("Only chrome configured currently")

    driver.implicitly_wait(10)
    yield driver
    driver.quit()

# -----------------------------
# URLs
# -----------------------------
@pytest.fixture
def app_url():
    return "http://localhost:5173"


@pytest.fixture
def api_base_url():
    return "http://1localhost:5000"


# -----------------------------
# Wait helper
# -----------------------------
@pytest.fixture
def wait():
    class WaitHelper:
        def __init__(self, driver):
            self.driver = driver

        def visible(self, locator, timeout=10):
            return WebDriverWait(self.driver, timeout).until(
                EC.visibility_of_element_located(locator)
            )

        def clickable(self, locator, timeout=10):
            return WebDriverWait(self.driver, timeout).until(
                EC.element_to_be_clickable(locator)
            )

    return WaitHelper


# -----------------------------
# Custom CLI options
# -----------------------------
def pytest_addoption(parser):
    parser.addoption(
        "--browser",
        action="store",
        default="chrome",
        help="Browser to use: chrome or firefox"
    )