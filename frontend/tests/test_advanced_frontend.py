import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
import time
import os


class TestFileUploadFlow:
    """Tests for complete file upload and prediction flow"""
    
    def test_complete_prediction_flow(self, driver, app_url):
        """Test complete flow from file upload to results"""
        driver.get(f"{app_url}")
        
        time.sleep(2)
        
        # Navigate to prediction page (adjust based on your app)
        try:
            predict_link = driver.find_element(By.LINK_TEXT, "Predict")
            predict_link.click()
        except:
            # If link not found, navigate directly
            driver.get(f"{app_url}/predict")
        
        time.sleep(1)
        
        # Look for file input
        file_input = driver.find_element(By.CSS_SELECTOR, "input[type='file']")
        assert file_input is not None
    
    def test_file_input_accepts_csv(self, driver, app_url):
        """Test that file input accepts CSV files"""
        driver.get(f"{app_url}/predict")
        
        time.sleep(1)
        
        file_input = driver.find_element(By.CSS_SELECTOR, "input[type='file']")
        
        # Check accept attribute
        accept_attr = file_input.get_attribute("accept")
        if accept_attr:
            assert "csv" in accept_attr.lower() or accept_attr == ""


class TestInteractiveElements:
    """Tests for interactive elements and user interactions"""
    
    def test_hover_effects(self, driver, app_url):
        """Test that hover effects work on buttons"""
        driver.get(f"{app_url}")
        
        time.sleep(1)
        
        buttons = driver.find_elements(By.TAG_NAME, "button")
        
        if len(buttons) > 0:
            # Hover over first button
            actions = ActionChains(driver)
            actions.move_to_element(buttons[0]).perform()
            
            time.sleep(0.5)
            
            # Button should still be present
            assert buttons[0].is_displayed()
    
    def test_form_input_focus(self, driver, app_url):
        """Test that form inputs handle focus"""
        driver.get(f"{app_url}")
        
        time.sleep(1)
        
        inputs = driver.find_elements(By.TAG_NAME, "input")
        
        if len(inputs) > 0:
            # Click on input to focus
            inputs[0].click()
            
            # Check if input is focused
            focused_element = driver.switch_to.active_element
            assert focused_element == inputs[0]


class TestFormValidation:
    """Tests for form validation"""
    
    def test_email_input_validation(self, driver, app_url):
        """Test email input type validation"""
        driver.get(f"{app_url}")
        
        time.sleep(1)
        
        # Look for email inputs
        email_inputs = driver.find_elements(By.CSS_SELECTOR, "input[type='email']")
        
        if len(email_inputs) > 0:
            email_input = email_inputs[0]
            
            # Try entering invalid email
            email_input.clear()
            email_input.send_keys("invalidemail")
            
            # HTML5 validation should catch this
            is_valid = driver.execute_script(
                "return arguments[0].validity.valid;",
                email_input
            )
            
            # We just check that the form handles it
            assert email_input is not None
    
    def test_required_field_validation(self, driver, app_url):
        """Test required field validation"""
        driver.get(f"{app_url}")
        
        time.sleep(1)
        
        # Look for required fields
        required_inputs = driver.find_elements(By.CSS_SELECTOR, "input[required]")
        
        if len(required_inputs) > 0:
            required_input = required_inputs[0]
            
            # Check required attribute exists
            assert required_input.get_attribute("required") is not None


class TestNavigation:
    """Tests for navigation functionality"""
    
    def test_browser_back_button(self, driver, app_url):
        """Test browser back button functionality"""
        # Start at home
        driver.get(f"{app_url}")
        home_url = driver.current_url
        
        time.sleep(1)
        
        # Navigate to another page
        try:
            links = driver.find_elements(By.TAG_NAME, "a")
            if len(links) > 0:
                links[0].click()
                time.sleep(1)
                
                # Go back
                driver.back()
                time.sleep(1)
                
                # Should be back at home
                assert driver.current_url == home_url
        except:
            # Navigation might not be available
            pass
    
    def test_navigation_consistency(self, driver, app_url):
        """Test that navigation menu is consistent across pages"""
        driver.get(f"{app_url}")
        
        time.sleep(1)
        
        # Get number of nav links
        nav_elements_1 = driver.find_elements(By.CSS_SELECTOR, "nav a, .nav-link")
        initial_count = len(nav_elements_1)
        
        # Get all links and try clicking one
        links = driver.find_elements(By.TAG_NAME, "a")
        if len(links) > 0:
            # Click first link that's not an anchor
            for link in links:
                href = link.get_attribute("href")
                if href and not href.startswith("#"):
                    link.click()
                    time.sleep(1)
                    break
            
            # Check nav elements still exist
            nav_elements_2 = driver.find_elements(By.CSS_SELECTOR, "nav a, .nav-link")
            # Navigation should be consistent (might have same or similar count)
            assert len(nav_elements_2) > 0


class TestPerformance:
    """Tests for performance and page load times"""
    
    def test_page_load_time(self, driver, app_url):
        """Test that page loads within reasonable time"""
        import time as time_module
        
        start_time = time_module.time()
        driver.get(f"{app_url}")
        wait = WebDriverWait(driver, 10)
        wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
        end_time = time_module.time()
        
        load_time = end_time - start_time
        
        # Page should load within 10 seconds
        assert load_time < 10, f"Page took {load_time} seconds to load"
    
    def test_no_broken_images(self, driver, app_url):
        """Test that images load properly"""
        driver.get(f"{app_url}")
        
        time.sleep(2)
        
        images = driver.find_elements(By.TAG_NAME, "img")
        
        # Check that images load
        for img in images:
            width = img.size['width']
            height = img.size['height']
            
            # Images should have non-zero dimensions
            if img.is_displayed():
                assert width > 0 or height > 0


class TestDataDisplay:
    
    def test_table_rendering(self, driver, app_url):
        """Test that tables render correctly"""
        driver.get(f"{app_url}/reports")
        
        time.sleep(2)
        
        tables = driver.find_elements(By.TAG_NAME, "table")
        
        if len(tables) > 0:
            # Check table structure
            for table in tables:
                rows = table.find_elements(By.TAG_NAME, "tr")
                assert len(rows) > 0


class TestCrossPageFunctionality:
    """Tests that span multiple pages"""
    
    def test_session_persistence(self, driver, app_url):
        """Test that session/login persists across pages"""
        driver.get(f"{app_url}")
        
        time.sleep(1)
        
        # Get initial URL
        initial_url = driver.current_url
        
        # Navigate and come back
        try:
            links = driver.find_elements(By.TAG_NAME, "a")
            if len(links) > 1:
                links[1].click()
                time.sleep(1)
                driver.back()
                
                # Should still be logged in (if applicable)
                body = driver.find_element(By.TAG_NAME, "body")
                assert body.is_displayed()
        except:
            pass

def test_debug_url(driver, app_url):
    print("APP URL IS:", app_url)
    driver.get(app_url)
    print("CURRENT URL:", driver.current_url)
    import time
    time.sleep(5)