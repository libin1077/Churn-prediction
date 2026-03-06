"""
Page Object Model for the Churn Prediction Application

This module demonstrates the Page Object Model pattern for organizing
Selenium tests in a maintainable and scalable way.
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class BasePage:
    """Base class for all page objects"""
    
    def __init__(self, driver, base_url):
        self.driver = driver
        self.base_url = base_url
        self.wait = WebDriverWait(driver, 10)
    
    def find_element(self, locator):
        """Find element with wait"""
        return self.wait.until(EC.presence_of_element_located(locator))
    
    def find_visible_element(self, locator):
        """Find visible element with wait"""
        return self.wait.until(EC.visibility_of_element_located(locator))
    
    def find_clickable_element(self, locator):
        """Find clickable element with wait"""
        return self.wait.until(EC.element_to_be_clickable(locator))
    
    def get_text(self, locator):
        """Get element text"""
        return self.find_element(locator).text
    
    def get_attribute(self, locator, attribute):
        """Get element attribute"""
        return self.find_element(locator).get_attribute(attribute)
    
    def click(self, locator):
        """Click element"""
        self.find_clickable_element(locator).click()
    
    def send_keys(self, locator, text):
        """Send keys to element"""
        element = self.find_element(locator)
        element.clear()
        element.send_keys(text)


class LoginPage(BasePage):
    """Login page object"""
    
    # Locators
    USERNAME_INPUT = (By.NAME, "username")
    PASSWORD_INPUT = (By.NAME, "password")
    LOGIN_BUTTON = (By.CSS_SELECTOR, "button[type='submit']")
    ERROR_MESSAGE = (By.CLASS_NAME, "error")
    
    def __init__(self, driver, base_url):
        super().__init__(driver, base_url)
        self.driver.get(self.base_url)
    
    def is_page_loaded(self):
        """Check if login page is loaded"""
        try:
            self.find_element(self.LOGIN_BUTTON)
            return True
        except:
            return False
    
    def login(self, username, password):
        """Perform login"""
        self.send_keys(self.USERNAME_INPUT, username)
        self.send_keys(self.PASSWORD_INPUT, password)
        self.click(self.LOGIN_BUTTON)
    
    def get_error_message(self):
        """Get error message if present"""
        try:
            return self.get_text(self.ERROR_MESSAGE)
        except:
            return None
    
    def is_login_successful(self):
        """Check if login was successful"""
        try:
            # Wait for redirect
            self.wait.until(EC.url_contains("dashboard"))
            return True
        except:
            return False


class DashboardPage(BasePage):
    """Dashboard page object"""
    
    # Locators
    DASHBOARD_TITLE = (By.TAG_NAME, "h1")
    NAVIGATION_MENU = (By.CSS_SELECTOR, "nav")
    PREDICT_LINK = (By.LINK_TEXT, "Predict")
    REPORTS_LINK = (By.LINK_TEXT, "Reports")
    LOGOUT_BUTTON = (By.CSS_SELECTOR, "[data-testid='logout']")
    
    def __init__(self, driver):
        super().__init__(driver, "")
    
    def get_title(self):
        """Get page title"""
        return self.get_text(self.DASHBOARD_TITLE)
    
    def is_navigation_visible(self):
        """Check if navigation is visible"""
        try:
            self.find_visible_element(self.NAVIGATION_MENU)
            return True
        except:
            return False
    
    def click_predict_link(self):
        """Navigate to predict page"""
        self.click(self.PREDICT_LINK)
        return PredictionPage(self.driver)
    
    def click_reports_link(self):
        """Navigate to reports page"""
        self.click(self.REPORTS_LINK)
        return ReportsPage(self.driver)
    
    def logout(self):
        """Logout user"""
        self.click(self.LOGOUT_BUTTON)
        return LoginPage(self.driver, "http://localhost:5173")


class PredictionPage(BasePage):
    """Prediction page object"""
    
    # Locators
    FILE_INPUT = (By.CSS_SELECTOR, "input[type='file']")
    UPLOAD_BUTTON = (By.CSS_SELECTOR, "button[type='submit']")
    RESULTS_CONTAINER = (By.CLASS_NAME, "results")
    CHURN_PROBABILITY = (By.CLASS_NAME, "churn-probability")
    TOP_FEATURES = (By.CLASS_NAME, "top-features")
    DOWNLOAD_BUTTON = (By.CSS_SELECTOR, "button.download")
    
    # Manual prediction locators
    FEATURE_INPUTS = (By.CLASS_NAME, "feature-input")
    PREDICT_BUTTON = (By.CSS_SELECTOR, "button.predict")
    
    def __init__(self, driver):
        super().__init__(driver, "")
    
    def upload_file(self, file_path):
        """Upload CSV file"""
        file_input = self.find_element(self.FILE_INPUT)
        file_input.send_keys(file_path)
        self.click(self.UPLOAD_BUTTON)
    
    def get_overall_churn_probability(self):
        """Get overall churn probability from results"""
        try:
            probability_text = self.get_text(self.CHURN_PROBABILITY)
            # Extract number from text
            return float(''.join(filter(str.isdigit, probability_text.split('.')[0])))
        except:
            return None
    
    def get_top_features(self):
        """Get list of top features"""
        try:
            features_element = self.find_element(self.TOP_FEATURES)
            feature_items = features_element.find_elements(By.TAG_NAME, "li")
            return [item.text for item in feature_items]
        except:
            return []
    
    def are_results_displayed(self):
        """Check if results are displayed"""
        try:
            self.find_visible_element(self.RESULTS_CONTAINER)
            return True
        except:
            return False
    
    def download_results(self):
        """Download prediction results"""
        self.click(self.DOWNLOAD_BUTTON)
    
    def predict_manual(self, feature_values):
        """Perform manual prediction with feature values"""
        feature_inputs = self.find_element(self.FEATURE_INPUTS)
        # Assuming feature_values is a list of numbers
        # This would need adjustment based on actual form structure
        self.click(self.PREDICT_BUTTON)


class ReportsPage(BasePage):
    """Reports page object"""
    
    # Locators
    REPORTS_TABLE = (By.TAG_NAME, "table")
    TABLE_ROWS = (By.TAG_NAME, "tr")
    REPORT_ITEM = (By.CLASS_NAME, "report-item")
    FILTER_INPUT = (By.CSS_SELECTOR, "input.filter")
    DELETE_BUTTON = (By.CSS_SELECTOR, "button.delete")
    
    def __init__(self, driver):
        super().__init__(driver, "")
    
    def get_report_count(self):
        """Get number of reports displayed"""
        try:
            table = self.find_element(self.REPORTS_TABLE)
            rows = table.find_elements(*self.TABLE_ROWS)
            return len(rows) - 1  # Subtract header row
        except:
            return 0
    
    def get_reports(self):
        """Get list of reports"""
        try:
            report_items = self.driver.find_elements(*self.REPORT_ITEM)
            reports = []
            for item in report_items:
                reports.append({
                    'text': item.text,
                    'element': item
                })
            return reports
        except:
            return []
    
    def filter_reports(self, filter_text):
        """Filter reports by text"""
        self.send_keys(self.FILTER_INPUT, filter_text)
    
    def delete_report(self, index):
        """Delete report by index"""
        delete_buttons = self.driver.find_elements(*self.DELETE_BUTTON)
        if index < len(delete_buttons):
            self.driver.execute_script("arguments[0].scrollIntoView();", delete_buttons[index])
            delete_buttons[index].click()
    
    def is_table_loaded(self):
        """Check if reports table is loaded"""
        try:
            self.find_visible_element(self.REPORTS_TABLE)
            return True
        except:
            return False


# Example usage in tests:
"""
def test_complete_prediction_flow(driver):
    '''Test complete prediction workflow using Page Objects'''
    
    # Login
    login_page = LoginPage(driver, "http://localhost:5173")
    assert login_page.is_page_loaded()
    login_page.login("testuser", "testpass")
    assert login_page.is_login_successful()
    
    # Navigate to dashboard
    dashboard = DashboardPage(driver)
    assert dashboard.is_navigation_visible()
    
    # Go to predictions
    prediction_page = dashboard.click_predict_link()
    
    # Upload file
    prediction_page.upload_file("/path/to/data.csv")
    assert prediction_page.are_results_displayed()
    
    # Check results
    probability = prediction_page.get_overall_churn_probability()
    assert probability is not None
    
    features = prediction_page.get_top_features()
    assert len(features) > 0
    
    # Download results
    prediction_page.download_results()
    
    # Navigate to reports
    reports_page = dashboard.click_reports_link()
    assert reports_page.is_table_loaded()
    
    # Logout
    dashboard.logout()
"""
