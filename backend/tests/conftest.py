import pytest
import sys
from unittest.mock import MagicMock, patch
import os

# Add parent directory to path to import app
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@pytest.fixture
def mock_mongo():
    """Mock MongoDB client and collections"""
    with patch('app.MongoClient') as mock_client:
        mock_db = MagicMock()
        mock_users = MagicMock()
        mock_reports = MagicMock()
        
        # Configure find_one to return None by default (user doesn't exist)
        mock_users.find_one.return_value = None
        mock_reports.find_one.return_value = None
        
        mock_client.return_value = mock_db
        mock_db.__getitem__.side_effect = lambda x: mock_users if x == 'users' else mock_reports
        mock_db.churndb = mock_db
        mock_db.churndb.__getitem__.side_effect = lambda x: mock_users if x == 'users' else mock_reports
        
        yield {
            'client': mock_client,
            'db': mock_db,
            'users': mock_users,
            'reports': mock_reports
        }


@pytest.fixture
def mock_model():
    """Mock the ML model and artifacts"""
    with patch('app.joblib.load') as mock_load:
        mock_model_obj = MagicMock()
        mock_label_encoders = {}
        mock_feature_names = ['feature1', 'feature2', 'feature3', 'feature4', 'feature5']
        
        # Setup mock model
        mock_model_obj.classes_ = [0, 1]
        mock_model_obj.predict.return_value = [0, 1, 0]
        mock_model_obj.predict_proba.return_value = [[0.7, 0.3], [0.2, 0.8], [0.9, 0.1]]
        
        # Mock joblib.load to return different objects
        def load_side_effect(path):
            if 'churn_model.pkl' in path:
                return mock_model_obj
            elif 'label_encoders.pkl' in path:
                return mock_label_encoders
            elif 'feature_names.pkl' in path:
                return mock_feature_names
            return None
        
        mock_load.side_effect = load_side_effect
        
        yield {
            'model': mock_model_obj,
            'encoders': mock_label_encoders,
            'features': mock_feature_names,
            'load': mock_load
        }


@pytest.fixture
def mock_shap():
    """Mock SHAP explainer"""
    with patch('app.shap.TreeExplainer') as mock_explainer_class:
        mock_explainer = MagicMock()
        mock_explainer_class.return_value = mock_explainer
        
        # Mock SHAP output
        mock_shap_values = MagicMock()
        mock_shap_values.values = [
            [[0.1, 0.3], [0.2, 0.4], [0.15, 0.35], [0.25, 0.45], [0.05, 0.25]]
        ]
        mock_explainer.return_value = mock_shap_values
        
        yield {
            'explainer_class': mock_explainer_class,
            'explainer': mock_explainer,
            'values': mock_shap_values
        }


@pytest.fixture
def app(mock_mongo, mock_model, mock_shap):
    """Flask test app fixture with mocked dependencies"""
    # Import after mocking
    from app import app as flask_app
    # Also patch the actual collections in the app module
    import app as app_module
    
    # Get the mock collections from the mock_mongo fixture
    app_module.users_collection = mock_mongo['users']
    app_module.reports_collection = mock_mongo['reports']
    
    flask_app.config['TESTING'] = True
    
    with flask_app.app_context():
        yield flask_app


@pytest.fixture
def client(app):
    """Flask test client fixture"""
    return app.test_client()


@pytest.fixture
def runner(app):
    """Flask CLI runner fixture"""
    return app.test_cli_runner()
