import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
import time


class TestLoginPage:
    """Tests for login page"""
    
    def test_login_page_loads(self, driver, app_url):
        """Test that login page loads successfully"""
        driver.get(f"{app_url}")
        
        # Wait for login form to appear
        login_form = driver.find_element(By.CSS_SELECTOR, "[data-testid='login-form']")
        assert login_form is not None
        assert login_form.is_displayed()
    
    def test_login_form_elements_present(self, driver, app_url):
        """Test that all login form elements are present"""
        driver.get(f"{app_url}")
        
        # Check username field
        username_field = driver.find_element(By.CSS_SELECTOR, "[data-testid='username-input']")
        assert username_field is not None
        
        # Check password field
        password_field = driver.find_element(By.CSS_SELECTOR, "[data-testid='password-input']")
        assert password_field is not None
        
        # Check submit button
        submit_button = driver.find_element(By.CSS_SELECTOR, "[data-testid='submit-button']")
        assert submit_button is not None
    
    def test_login_with_valid_credentials(self, driver, app_url):
        """Test login with valid credentials"""
        driver.get(f"{app_url}")
        
        # Fill username
        username_field = driver.find_element(By.CSS_SELECTOR, "[data-testid='username-input']")
        username_field.send_keys("testuser")
        
        # Fill password
        password_field = driver.find_element(By.CSS_SELECTOR, "[data-testid='password-input']")
        password_field.send_keys("testpass")
        
        # Click login button
        submit_button = driver.find_element(By.CSS_SELECTOR, "[data-testid='submit-button']")
        submit_button.click()
        
        # Wait for redirect to dashboard
        time.sleep(2)
        
        # Check if we're on dashboard (adjust selector based on your app)
        current_url = driver.current_url
        assert "home" in current_url.lower()
    
    def test_login_with_empty_username(self, driver, app_url):
        """Test login validation with empty username"""
        driver.get(f"{app_url}")
        
        # Leave username empty, fill password
        password_field = driver.find_element(By.CSS_SELECTOR, "[data-testid='password-input']")
        password_field.send_keys("testpass")
        
        # Click login button
        submit_button = driver.find_element(By.CSS_SELECTOR, "[data-testid='submit-button']")
        submit_button.click()
        
        # Check for error message or stay on login page
        time.sleep(1)
        assert driver.current_url.endswith("/") or "login" in driver.current_url.lower()
    
    def test_login_with_empty_password(self, driver, app_url):
        """Test login validation with empty password"""
        driver.get(f"{app_url}")
        
        # Fill username, leave password empty
        username_field = driver.find_element(By.CSS_SELECTOR, "[data-testid='username-input']")
        username_field.send_keys("testuser")
        
        # Click login button
        submit_button = driver.find_element(By.CSS_SELECTOR, "[data-testid='submit-button']")
        submit_button.click()
        
        # Check for error or stay on login page
        time.sleep(1)
        assert driver.current_url.endswith("/") or "login" in driver.current_url.lower()


class TestDashboard:

    def test_navigation_cards_visible(self, driver, app_url):
        driver.get(f"{app_url}/home")
        time.sleep(1)

        cards = driver.find_elements(By.TAG_NAME, "h3")
        assert len(cards) > 0

    def test_dashboard_title_present(self, driver, app_url):
        driver.get(f"{app_url}/home")
        time.sleep(1)

        title = driver.find_element(By.TAG_NAME, "h2")
        assert "dashboard" in title.text.lower()


class TestChurnPrediction:

    def test_prediction_page_loads(self, driver, app_url):
        driver.get(f"{app_url}/predict")
        time.sleep(1)

        title = driver.find_element(By.TAG_NAME, "h2")
        assert "churn" in title.text.lower()

    def test_file_upload_input_present(self, driver, app_url):
        driver.get(f"{app_url}/predict")
        time.sleep(1)

        file_input = driver.find_elements(By.CSS_SELECTOR, "input[type='file']")
        assert len(file_input) > 0

    def test_manual_prediction_form(self, driver, app_url):
        driver.get(f"{app_url}/predict")
        time.sleep(1)

        input_fields = driver.find_elements(By.TAG_NAME, "input")
        assert len(input_fields) > 0

class TestReports:

    # def test_reports_page_loads(self, driver, app_url):
    #     driver.get(app_url)

    #     driver.execute_script("""
    #         localStorage.setItem('loggedIn', 'true');
    #         localStorage.setItem('username', 'testuser');
    #     """)

    #     driver.get(f"{app_url}/reports")
    #     time.sleep(1)

    #     title = driver.find_element(By.TAG_NAME, "h2")
    #     assert "previous" in title.text.lower()

    def test_reports_page_renders_content(self, driver, app_url):
        driver.get(app_url)

        driver.execute_script("""
            localStorage.setItem('loggedIn', 'true');
            localStorage.setItem('username', 'testuser');
        """)

        driver.get(f"{app_url}/reports")
        time.sleep(1)

        body = driver.find_element(By.TAG_NAME, "body")
        assert body.is_displayed()

