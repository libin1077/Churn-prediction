# Selenium Testing with Pytest

This guide covers browser automation testing using Selenium with Pytest for your Churn Prediction application.

## Installation

All dependencies have been installed. To install additional Selenium packages:

```bash
pip install selenium webdriver-manager pytest-selenium
```

### Key Packages:
- **selenium** - Browser automation library
- **webdriver-manager** - Automatically manages WebDriver versions
- **pytest-selenium** - Pytest plugin for Selenium integration

## Project Structure

```
frontend/
├── src/
├── tests/
│   ├── __init__.py
│   ├── conftest.py              # Selenium fixtures and configuration
│   ├── test_frontend.py         # Basic UI tests
│   └── test_advanced_frontend.py# Advanced functionality tests
├── pytest.ini                   # Pytest configuration
└── vite.config.js

backend/
├── app.py
├── tests/
│   ├── conftest.py
│   ├── test_app.py
│   └── test_email_utils.py
└── pytest.ini
```

## Running Selenium Tests

### Run all frontend tests
```bash
cd frontend
pytest tests/
```

### Run with verbose output
```bash
pytest tests/ -v
```

### Run specific test file
```bash
pytest tests/test_frontend.py
```

### Run specific test class
```bash
pytest tests/test_frontend.py::TestLoginPage
```

### Run specific test function
```bash
pytest tests/test_frontend.py::TestLoginPage::test_login_page_loads
```

### Run with different browsers

#### Chrome (default)
```bash
pytest tests/ --browser=chrome
```

#### Firefox
```bash
pytest tests/ --browser=firefox
```

### Run in headless mode (no GUI window)
```bash
pytest tests/ --headless
```

### Run tests matching a pattern
```bash
pytest -k "login"  # Runs all tests with "login" in the name
```

### Run only UI tests
```bash
pytest -m "ui"
```

### Skip slow tests
```bash
pytest -m "not slow"
```

### Show print statements during tests
```bash
pytest -s
```

## Test Organization

### TestLoginPage
Tests for login functionality:
- Page loads correctly
- Form elements present
- Valid login flows
- Form validation

### TestDashboard
Tests for dashboard:
- Navigation menu visibility
- Page titles
- Layout consistency

### TestChurnPrediction
Tests for prediction functionality:
- Prediction form loading
- File upload inputs
- Manual prediction forms

### TestReports
Tests for reports page:
- Report page loading
- Table/list rendering
- Data display

### TestFileUploadFlow
Tests for file upload:
- Complete prediction flow
- CSV file acceptance
- Result display

### TestInteractiveElements
Tests for user interactions:
- Hover effects
- Form focus
- Button clicks

### TestFormValidation
Tests for form validation:
- Email validation
- Required fields
- Input constraints

### TestNavigation
Tests for page navigation:
- Browser back button
- Navigation menu consistency
- Cross-page functionality

### TestPerformance
Tests for performance:
- Page load times
- Image loading
- Resource loading

### TestAccessibility
Tests for accessibility:
- Labels on form inputs
- Page titles
- Semantic HTML

## Key Features in conftest.py

### Fixtures

#### `driver`
Main WebDriver fixture that handles both Chrome and Firefox:
```python
def test_example(driver):
    driver.get("http://localhost:5173")
    assert "Churn" in driver.title
```

#### `chrome_driver`
Chrome-specific WebDriver with options configured

#### `firefox_driver`
Firefox-specific WebDriver

#### `app_url`
Base URL for frontend (default: `http://localhost:5173`)

#### `api_base_url`
Base URL for backend API (default: `http://localhost:5000`)

#### `wait`
Helper for explicit waits:
```python
def test_with_wait(driver, wait):
    wait_helper = wait(driver)
    element = wait_helper.wait_for_element_visible((By.ID, "my-id"))
    assert element.is_displayed()
```

## Common Locating Strategies

```python
from selenium.webdriver.common.by import By

# Find by ID
driver.find_element(By.ID, "login-button")

# Find by NAME
driver.find_element(By.NAME, "username")

# Find by CLASS
driver.find_element(By.CLASS_NAME, "form-input")

# Find by TAG
driver.find_element(By.TAG_NAME, "button")

# Find by CSS SELECTOR
driver.find_element(By.CSS_SELECTOR, ".btn-primary")

# Find by XPATH
driver.find_element(By.XPATH, "//button[@id='submit']")

# Find by LINK TEXT
driver.find_element(By.LINK_TEXT, "Click Here")

# Find by PARTIAL LINK TEXT
driver.find_element(By.PARTIAL_LINK_TEXT, "Click")
```

## Common Assertions

```python
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Check element displayed
assert element.is_displayed()

# Check element enabled
assert element.is_enabled()

# Check element selected
assert element.is_selected()

# Check text content
assert "Expected Text" in element.text

# Check attribute
assert element.get_attribute("href") == "/page"

# Wait for element (explicit wait)
wait = WebDriverWait(driver, 10)
wait.until(EC.presence_of_element_located((By.ID, "my-element")))

# Wait for element visible
wait.until(EC.visibility_of_element_located((By.ID, "my-element")))

# Wait for element clickable
wait.until(EC.element_to_be_clickable((By.ID, "my-button")))
```

## Common Actions

```python
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys

# Click
element.click()

# Send keys
element.send_keys("text to type")

# Clear field
element.clear()

# Submit form
element.submit()

# Hover
actions = ActionChains(driver)
actions.move_to_element(element).perform()

# Right click
actions.context_click(element).perform()

# Double click
actions.double_click(element).perform()

# Drag and drop
actions.drag_and_drop(source, target).perform()

# Keyboard shortcuts
element.send_keys(Keys.ENTER)
element.send_keys(Keys.TAB)
element.send_keys(Keys.ESCAPE)
element.send_keys(Keys.CONTROL + 'a')  # Ctrl+A
```

## Waits

### Implicit Wait
Applied globally to all element lookups:
```python
driver.implicitly_wait(10)  # Configured in fixture
```

### Explicit Wait
Used for specific conditions:
```python
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

wait = WebDriverWait(driver, 10)

# Wait for element present
wait.until(EC.presence_of_element_located((By.ID, "my-element")))

# Wait for element visible
wait.until(EC.visibility_of_element_located((By.CLASS_NAME, "loader")))

# Wait for element clickable
wait.until(EC.element_to_be_clickable((By.ID, "submit-btn")))

# Wait for custom condition
wait.until(lambda d: d.find_element(By.ID, "result").text != "")
```

### Fluent Wait
More flexible with retry logic:
```python
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By

wait = WebDriverWait(driver, 10, poll_frequency=0.5)
element = wait.until(
    lambda d: d.find_element(By.CLASS_NAME, "dynamic-content")
)
```

## Best Practices

1. **Use Waits, Not Sleep**
   ```python
   # Bad
   import time
   time.sleep(5)
   
   # Good
   wait.until(EC.visibility_of_element_located((By.ID, "element")))
   ```

2. **Use Descriptive Test Names**
   ```python
   def test_user_can_login_with_valid_credentials(self, driver):
       # Clear what the test does
       pass
   ```

3. **Test One Thing Per Test**
   ```python
   # Bad - tests multiple things
   def test_login_and_navigate(self, driver):
       login()
       navigate()
   
   # Good - tests one thing
   def test_login_success(self, driver):
       login()
       assert "dashboard" in driver.current_url
   ```

4. **Use Page Object Pattern for Complex Apps**
   ```python
   class LoginPage:
       def __init__(self, driver):
           self.driver = driver
       
       def login(self, username, password):
           self.driver.find_element(By.NAME, "username").send_keys(username)
           self.driver.find_element(By.NAME, "password").send_keys(password)
           self.driver.find_element(By.CSS_SELECTOR, "button").click()
   
   def test_login(driver):
       login_page = LoginPage(driver)
       login_page.login("user", "pass")
   ```

5. **Handle Stale Element References**
   ```python
   from selenium.common.exceptions import StaleElementReferenceException
   
   try:
       element.click()
   except StaleElementReferenceException:
       # Re-find the element
       element = driver.find_element(By.ID, "my-element")
       element.click()
   ```

6. **Use Fixtures for Setup/Teardown**
   ```python
   @pytest.fixture
   def logged_in_driver(driver):
       driver.get("http://localhost:5173")
       # Perform login
       yield driver
       # Cleanup after test
   ```

## Debugging Tips

### View Page Source
```python
print(driver.page_source)
```

### Take Screenshot
```python
driver.save_screenshot("screenshot.png")
```

### Print Current URL
```python
print(driver.current_url)
```

### Print Element Text
```python
print(element.text)
```

### Get Browser Console Logs
```python
logs = driver.get_log('browser')
for log in logs:
    print(log)
```

### Run with Debug Output
```bash
pytest -s tests/test_frontend.py::TestLoginPage::test_login_page_loads
```

## CI/CD Integration

### GitHub Actions Example
```yaml
name: Selenium Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
      - run: pip install -r requirements.txt
      - run: pytest frontend/tests/ --headless --browser=chrome
```

## Troubleshooting

### WebDriver Not Found
```bash
# webdriver-manager should handle this, but if not:
pip install webdriver-manager --upgrade
```

### Element Not Found
- Check selectors match your HTML
- Wait for element to load: `wait.until(EC.presence_of_element_located(...))`
- Use browser DevTools to inspect element

### Stale Element Reference
- Element is no longer attached to DOM
- Re-find the element after page changes
- Use explicit waits to wait for new elements

### Timeout Errors
- Increase wait timeout: `WebDriverWait(driver, 20)`
- Check if element exists at all
- Verify application is running

### Port Already in Use
- Frontend: Default `5173`, change in vite.config.js
- Backend: Default `5000`, change in app.py

## Resources

- [Selenium Documentation](https://www.selenium.dev/documentation/)
- [Pytest Documentation](https://docs.pytest.org/)
- [Selenium with Python](https://selenium-python.readthedocs.io/)
- [pytest-selenium](https://pytest-selenium.readthedocs.io/)
- [WebDriver Manager](https://github.com/SergeyPirogov/webdriver_manager)
