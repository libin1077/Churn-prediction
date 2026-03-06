# Testing Guide with Pytest

This guide explains how to use pytest to test your Flask application.

## Installation

All dependencies have been installed. To install additional testing packages:

```bash
pip install pytest pytest-flask pytest-mock
```

## Project Structure

```
backend/
├── app.py
├── email_utils.py
├── pytest.ini         # Pytest configuration
├── requirements.txt
└── tests/
    ├── __init__.py
    ├── conftest.py          # Shared fixtures for all tests
    ├── test_app.py          # Tests for Flask endpoints and functions
    └── test_email_utils.py  # Tests for email utilities
```

## Running Tests

### Run all tests
```bash
pytest
```

### Run tests with verbose output
```bash
pytest -v
```

### Run specific test file
```bash
pytest tests/test_app.py
```

### Run specific test class
```bash
pytest tests/test_app.py::TestRegisterEndpoint
```

### Run specific test function
```bash
pytest tests/test_app.py::TestRegisterEndpoint::test_register_success
```

### Run tests with coverage report
```bash
pip install pytest-cov
pytest --cov=. --cov-report=html
```

### Run tests and show print statements
```bash
pytest -s
```

### Run tests matching a pattern
```bash
pytest -k "register"  # Runs all tests with "register" in the name
```

## Test Structure Overview

### conftest.py (Fixtures)
Contains shared test fixtures:
- `mock_mongo` - Mocks MongoDB client and collections
- `mock_model` - Mocks the ML model and artifacts
- `mock_shap` - Mocks SHAP explainer
- `app` - Flask test application with all mocks applied
- `client` - Flask test client for making requests
- `runner` - Flask CLI runner

### test_app.py (Flask App Tests)

**TestPreprocessDataframe**
- Tests data preprocessing logic
- Verifies ID columns removal
- Checks null value handling
- Validates Churn column removal

**TestGenerateThesisFromXai**
- Tests thesis generation with and without features
- Validates output structure

**TestRegisterEndpoint**
- Tests successful registration
- Tests validation (missing username/password)
- Tests duplicate user prevention

**TestLoginEndpoint**
- Tests successful login
- Tests user not found scenario
- Tests invalid password handling

**TestModelSchemaEndpoint**
- Tests model schema retrieval

**TestPredictFileEndpoint**
- Tests file upload handling
- Tests CSV predictions
- Tests error handling

**TestPredictManualEndpoint**
- Tests manual data prediction
- Tests validation

**TestDownloadEndpoint**
- Tests CSV download functionality

**TestReportsEndpoint**
- Tests report retrieval

### test_email_utils.py (Email Tests)

**TestEmailUtilities**
- Tests email sending functionality
- Tests email formatting
- Tests error handling

## Key Testing Concepts

### Mocking
Tests use `unittest.mock` to mock external dependencies:
- MongoDB connections
- ML model predictions
- SHAP explanations
- Email services

### Fixtures
Pytest fixtures provide reusable test setup:
- `@pytest.fixture` decorator creates fixtures
- Fixtures can be dependency-injected into tests
- Fixtures support setup and teardown

### Assertions
Common assertions used:
```python
assert response.status_code == 200
assert 'key' in response.json
assert result == expected_value
assert isinstance(obj, type)
```

## Example: Testing a New Endpoint

1. Open `tests/test_app.py`
2. Create a new test class:
```python
class TestNewEndpoint:
    def test_new_endpoint_success(self, client):
        response = client.post('/new-endpoint', json={'key': 'value'})
        assert response.status_code == 200
        assert 'expected_key' in response.json
```

3. Run your test:
```bash
pytest tests/test_app.py::TestNewEndpoint::test_new_endpoint_success
```

## Debugging Failed Tests

### Verbose Output
```bash
pytest -v --tb=long
```

### Show Print Statements
```bash
pytest -s
```

### Drop into Python Debugger
Add `import pdb; pdb.set_trace()` in your test to break execution

### Run Single Test
```bash
pytest -v tests/test_app.py::SpecificTestClass::specific_test_function
```

## Coverage Report

Generate coverage report to see which code is tested:
```bash
pytest --cov=. --cov-report=html
```

This creates an `htmlcov/index.html` file showing coverage metrics.

## CI/CD Integration

To run tests in a CI/CD pipeline, add to your script:
```bash
pytest --junit-xml=test-results.xml --cov=. --cov-report=xml
```

## Common Issues

### Import Errors
- Ensure `conftest.py` is in the tests directory
- Make sure to import app modules after fixtures are applied

### Mock Not Working
- Check that patching path matches the import location
- Verify mock setup before test execution

### Database Errors
- All MongoDB calls should be mocked in tests
- Review `mock_mongo` fixture if issues persist

## Resources

- [Pytest Documentation](https://docs.pytest.org/)
- [pytest-flask](https://pytest-flask.readthedocs.io/)
- [unittest.mock](https://docs.python.org/3/library/unittest.mock.html)
- [Flask Testing](https://flask.palletsprojects.com/testing/)
