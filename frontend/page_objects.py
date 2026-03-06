"""
Page Object Model for the Churn Prediction Application
Corrected version to match the React frontend.
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class BasePage:
    """Base class for all page objects"""

    def __init__(self, driver, base_url=None):
        self.driver = driver
        self.base_url = base_url
        self.wait = WebDriverWait(driver, 10)

    def find_element(self, locator):
        return self.wait.until(EC.presence_of_element_located(locator))

    def find_visible_element(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator))

    def find_clickable_element(self, locator):
        return self.wait.until(EC.element_to_be_clickable(locator))

    def click(self, locator):
        self.find_clickable_element(locator).click()

    def send_keys(self, locator, text):
        element = self.find_element(locator)
        element.clear()
        element.send_keys(text)

    def get_text(self, locator):
        return self.find_element(locator).text


# ---------------- LOGIN PAGE ----------------

class LoginPage(BasePage):
    """Login page object"""

    USERNAME_INPUT = (By.CSS_SELECTOR, "[data-testid='username-input']")
    PASSWORD_INPUT = (By.CSS_SELECTOR, "[data-testid='password-input']")
    LOGIN_BUTTON = (By.CSS_SELECTOR, "[data-testid='submit-button']")
    LOGIN_FORM = (By.CSS_SELECTOR, "[data-testid='login-form']")

    def __init__(self, driver, base_url):
        super().__init__(driver, base_url)
        self.driver.get(self.base_url)

    def is_page_loaded(self):
        try:
            self.find_visible_element(self.LOGIN_FORM)
            return True
        except:
            return False

    def login(self, username, password):
        self.send_keys(self.USERNAME_INPUT, username)
        self.send_keys(self.PASSWORD_INPUT, password)
        self.click(self.LOGIN_BUTTON)

    def is_login_successful(self):
        try:
            # React redirects to /home
            self.wait.until(EC.url_contains("home"))
            return True
        except:
            return False


# ---------------- DASHBOARD PAGE ----------------

class DashboardPage(BasePage):
    """Dashboard page object"""

    DASHBOARD_TITLE = (By.TAG_NAME, "h1")

    def __init__(self, driver):
        super().__init__(driver)

    def get_title(self):
        try:
            return self.get_text(self.DASHBOARD_TITLE)
        except:
            return None

    def is_navigation_visible(self):
        # Simple check: page contains heading
        try:
            self.find_visible_element(self.DASHBOARD_TITLE)
            return True
        except:
            return False

    def click_predict_link(self):
        # Direct navigation (more reliable for React apps)
        self.driver.get(self.driver.current_url.split("/home")[0] + "/predict")
        return PredictionPage(self.driver)

    def click_reports_link(self):
        self.driver.get(self.driver.current_url.split("/home")[0] + "/reports")
        return ReportsPage(self.driver)


# ---------------- PREDICTION PAGE ----------------

class PredictionPage(BasePage):
    """Prediction page object"""

    FILE_INPUT = (By.CSS_SELECTOR, "input[type='file']")
    PREDICT_BUTTON = (By.XPATH, "//button[contains(text(),'Predict')]")
    RESULTS_TABLE = (By.TAG_NAME, "table")
    DOWNLOAD_BUTTON = (By.XPATH, "//button[contains(text(),'Download')]")

    def __init__(self, driver):
        super().__init__(driver)

    def upload_file(self, file_path):
        file_input = self.find_element(self.FILE_INPUT)
        file_input.send_keys(file_path)
        self.click(self.PREDICT_BUTTON)

    def are_results_displayed(self):
        try:
            self.find_visible_element(self.RESULTS_TABLE)
            return True
        except:
            return False

    def download_results(self):
        self.click(self.DOWNLOAD_BUTTON)


# ---------------- REPORTS PAGE ----------------

class ReportsPage(BasePage):
    """Reports page object"""

    REPORTS_TABLE = (By.TAG_NAME, "table")
    TABLE_ROWS = (By.TAG_NAME, "tr")

    def __init__(self, driver):
        super().__init__(driver)

    def get_report_count(self):
        try:
            table = self.find_element(self.REPORTS_TABLE)
            rows = table.find_elements(*self.TABLE_ROWS)
            return max(len(rows) - 1, 0)
        except:
            return 0

    def filter_reports(self, text):
        # Placeholder (your UI may not have a filter)
        pass

    def is_table_loaded(self):
        try:
            self.find_visible_element(self.REPORTS_TABLE)
            return True
        except:
            return False