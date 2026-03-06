import pytest
import pandas as pd
import numpy as np
from unittest.mock import MagicMock, patch, PropertyMock
import json


class TestPreprocessDataframe:
    """Test the preprocess_dataframe function"""
    
    def test_preprocess_removes_id_columns(self):
        """Test that ID columns are removed"""
        from app import preprocess_dataframe
        
        df = pd.DataFrame({
            'CustomerID': [1, 2, 3],
            'feature1': [10, 20, 30],
            'feature2': [100, 200, 300]
        })
        
        with patch.dict('app.label_encoders', {}):
            with patch('app.feature_names', ['feature1', 'feature2']):
                result_df, X = preprocess_dataframe(df)
        
        assert 'CustomerID' not in result_df.columns
    
    def test_preprocess_fills_numeric_nulls(self):
        """Test that numeric columns are filled with median"""
        from app import preprocess_dataframe
        
        df = pd.DataFrame({
            'feature1': [10, 20, np.nan],
            'feature2': [100, 200, 300]
        })
        
        with patch.dict('app.label_encoders', {}):
            with patch('app.feature_names', ['feature1', 'feature2']):
                result_df, X = preprocess_dataframe(df)
        
        assert result_df['feature1'].notna().all()
    
    def test_preprocess_removes_churn_column(self):
        """Test that Churn column is removed from output"""
        from app import preprocess_dataframe
        
        df = pd.DataFrame({
            'feature1': [10, 20, 30],
            'Churn': [0, 1, 0]
        })
        
        with patch.dict('app.label_encoders', {}):
            with patch('app.feature_names', ['feature1']):
                result_df, X = preprocess_dataframe(df)
        
        assert 'Churn' not in result_df.columns


class TestGenerateThesisFromXai:
    """Test the thesis generation function"""
    
    def test_thesis_generation_empty_features(self, app):
        """Test thesis generation with empty features"""
        from app import generate_thesis_from_xai
        
        result = generate_thesis_from_xai([], 25.5)
        
        assert 'thesis_analysis' in result
        assert 'common_reason' in result
        assert 'avoid_churn_points' in result
        assert isinstance(result['avoid_churn_points'], list)
    
    def test_thesis_generation_with_features(self, app):
        """Test thesis generation with actual features"""
        from app import generate_thesis_from_xai
        
        top_features = [
            {'feature': 'MonthlyCharges', 'impact': 0.20},
            {'feature': 'ContractLength', 'impact': 0.12},
            {'feature': 'TechSupport', 'impact': 0.08}
        ]
        
        result = generate_thesis_from_xai(top_features, 42.5)
        
        assert 'MonthlyCharges' in result['thesis_analysis']
        assert len(result['avoid_churn_points']) == 5
        assert result['common_reason'].startswith('Customers are primarily')


class TestRegisterEndpoint:
    """Test the /register endpoint"""
    
    def test_register_success(self, client, app):
        """Test successful user registration"""
        response = client.post('/register', 
            json={'username': 'testuser', 'password': 'testpass'}
        )
        
        assert response.status_code == 200
        assert response.json['success'] == True
    
    def test_register_missing_username(self, client):
        """Test registration with missing username"""
        response = client.post('/register', 
            json={'password': 'testpass'}
        )
        
        assert response.status_code == 400
        assert 'required' in response.json['error'].lower()
    
    def test_register_missing_password(self, client):
        """Test registration with missing password"""
        response = client.post('/register', 
            json={'username': 'testuser'}
        )
        
        assert response.status_code == 400
        assert 'required' in response.json['error'].lower()
    
    def test_register_user_exists(self, client, app):
        """Test registration with existing username"""
        from app import users_collection
        
        # Mock find_one to simulate existing user
        users_collection.find_one = MagicMock(return_value={'username': 'testuser'})
        
        response = client.post('/register', 
            json={'username': 'testuser', 'password': 'testpass'}
        )
        
        assert response.status_code == 400
        assert 'already exists' in response.json['error']


class TestLoginEndpoint:
    """Test the /login endpoint"""
    
    def test_login_success(self, client, app):
        """Test successful login"""
        from app import users_collection, bcrypt
        
        hashed_password = bcrypt.generate_password_hash('testpass').decode('utf-8')
        users_collection.find_one = MagicMock(
            return_value={'username': 'testuser', 'password': hashed_password}
        )
        
        response = client.post('/login', 
            json={'username': 'testuser', 'password': 'testpass'}
        )
        
        assert response.status_code == 200
        assert response.json['success'] == True
        assert response.json['username'] == 'testuser'
    
    def test_login_user_not_found(self, client, app):
        """Test login with non-existent user"""
        from app import users_collection
        
        users_collection.find_one = MagicMock(return_value=None)
        
        response = client.post('/login', 
            json={'username': 'nonexistent', 'password': 'testpass'}
        )
        
        assert response.status_code == 401
        assert 'not found' in response.json['error'].lower()
    
    def test_login_invalid_password(self, client, app):
        """Test login with invalid password"""
        from app import users_collection, bcrypt
        
        hashed_password = bcrypt.generate_password_hash('correctpass').decode('utf-8')
        users_collection.find_one = MagicMock(
            return_value={'username': 'testuser', 'password': hashed_password}
        )
        
        response = client.post('/login', 
            json={'username': 'testuser', 'password': 'wrongpass'}
        )
        
        assert response.status_code == 401
        assert 'invalid' in response.json['error'].lower()


class TestModelSchemaEndpoint:
    """Test the /model-schema endpoint"""
    
    def test_model_schema_returns_features(self, client, app):
        """Test that model schema returns feature names"""
        response = client.get('/model-schema')
        
        assert response.status_code == 200
        assert 'features' in response.json
        assert 'categories' in response.json
        assert isinstance(response.json['features'], list)


class TestPredictFileEndpoint:
    """Test the /predict endpoint for file uploads"""
    
    def test_predict_no_file(self, client):
        """Test prediction without file"""
        response = client.post('/predict')
        
        assert response.status_code == 400
        assert 'file' in response.json['error'].lower()
    
    def test_predict_invalid_file_type(self, client):
        """Test prediction with unsupported file type"""
        from io import BytesIO
        
        data = {
            'file': (BytesIO(b'test'), 'test.txt'),
            'username': 'testuser'
        }
        
        response = client.post('/predict', data=data, content_type='multipart/form-data')
        
        assert response.status_code == 400
        assert 'unsupported' in response.json['error'].lower()
    
    def test_predict_csv_success(self, client, app):
        """Test successful prediction with CSV"""
        from io import BytesIO, StringIO
        import csv
        
        # Create a sample CSV using StringIO then encode to BytesIO
        csv_text = StringIO()
        writer = csv.DictWriter(csv_text, fieldnames=['feature1', 'feature2', 'feature3', 'feature4', 'feature5'])
        writer.writeheader()
        writer.writerow({
            'feature1': '10', 'feature2': '20', 'feature3': '30', 
            'feature4': '40', 'feature5': '50'
        })
        csv_buffer = BytesIO(csv_text.getvalue().encode())
        csv_buffer.seek(0)
        
        with patch('app.compute_shap_top_features') as mock_shap:
            with patch('app.generate_thesis_from_xai') as mock_thesis:
                mock_shap.return_value = [{'feature': 'feature1', 'impact': 0.25}]
                mock_thesis.return_value = {
                    'thesis_analysis': 'Test analysis',
                    'common_reason': 'Test reason',
                    'avoid_churn_points': ['Point 1', 'Point 2']
                }
                
                data = {
                    'file': (csv_buffer, 'test.csv'),
                    'username': 'testuser'
                }
                
                response = client.post('/predict', data=data, content_type='multipart/form-data')
        
        assert response.status_code == 200
        assert 'overall_churn_probability' in response.json
        assert 'records' in response.json


class TestPredictManualEndpoint:
    """Test the /predict-manual endpoint"""
    
    def test_predict_manual_no_data(self, client):
        """Test manual prediction without data"""
        response = client.post('/predict-manual', 
            json={'username': 'testuser', 'data': []}
        )
        
        assert response.status_code == 400
        assert 'no data' in response.json['error'].lower()
    
    def test_predict_manual_success(self, client, app):
        """Test successful manual prediction"""
        test_data = [
            {
                'feature1': 10, 'feature2': 20, 'feature3': 30,
                'feature4': 40, 'feature5': 50
            }
        ]
        
        with patch('app.compute_shap_top_features') as mock_shap:
            with patch('app.generate_thesis_from_xai') as mock_thesis:
                mock_shap.return_value = [{'feature': 'feature1', 'impact': 0.25}]
                mock_thesis.return_value = {
                    'thesis_analysis': 'Test analysis',
                    'common_reason': 'Test reason',
                    'avoid_churn_points': ['Point 1']
                }
                
                response = client.post('/predict-manual', 
                    json={'username': 'testuser', 'data': test_data}
                )
        
        assert response.status_code == 200
        assert 'overall_churn_probability' in response.json
        assert 'churn_counts' in response.json


class TestDownloadEndpoint:
    """Test the /download endpoint"""
    
    def test_download_success(self, client):
        """Test successful CSV download"""
        data = [
            {'feature1': 10, 'churn_prediction': 0},
            {'feature1': 20, 'churn_prediction': 1}
        ]
        
        response = client.post('/download', json=data)
        
        assert response.status_code == 200
        assert response.content_type == 'text/csv; charset=utf-8'


class TestReportsEndpoint:
    """Test the /reports endpoint"""
    
    def test_get_reports_success(self, client, app):
        """Test retrieving reports for a user"""
        from app import reports_collection
        
        sample_reports = [
            {'username': 'testuser', 'overall_churn_probability': 45.5},
            {'username': 'testuser', 'overall_churn_probability': 38.2}
        ]
        
        reports_collection.find = MagicMock(return_value=sample_reports)
        
        response = client.get('/reports/testuser')
        
        assert response.status_code == 200
        assert isinstance(response.json, list)
    
    def test_get_reports_empty(self, client, app):
        """Test retrieving reports when none exist"""
        from app import reports_collection
        
        reports_collection.find = MagicMock(return_value=[])
        
        response = client.get('/reports/nonexistent')
        
        assert response.status_code == 200
        assert response.json == []
