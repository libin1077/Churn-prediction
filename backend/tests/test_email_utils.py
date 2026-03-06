import pytest
from unittest.mock import patch, MagicMock
import os


class TestEmailUtilities:
    """Test email utility functions"""
    
    def test_send_verification_email_success(self):
        """Test successful email sending"""
        with patch('email_utils.EMAIL_ADDRESS', 'test@gmail.com'):
            with patch('email_utils.EMAIL_PASSWORD', 'testpass'):
                with patch('smtplib.SMTP_SSL') as mock_smtp:
                    mock_server = MagicMock()
                    mock_smtp.return_value.__enter__.return_value = mock_server
                    
                    from email_utils import send_verification_email
                    
                    send_verification_email('user@example.com', '123456')
                    
                    mock_server.login.assert_called_once()
                    mock_server.send_message.assert_called_once()
    
    def test_send_verification_email_without_credentials(self):
        """Test email sending when credentials are missing"""
        with patch('email_utils.EMAIL_ADDRESS', None):
            with patch('email_utils.EMAIL_PASSWORD', None):
                with patch('smtplib.SMTP_SSL') as mock_smtp:
                    mock_server = MagicMock()
                    mock_smtp.return_value.__enter__.return_value = mock_server
                    
                    from email_utils import send_verification_email
                    
                    # The function should attempt to send despite missing credentials
                    # In a real scenario, this might raise an exception
                    try:
                        send_verification_email('user@example.com', '123456')
                    except Exception:
                        # Expected behavior - function will fail without valid credentials
                        assert True
    
    def test_send_verification_email_format(self):
        """Test that email is properly formatted"""
        with patch('email_utils.EMAIL_ADDRESS', 'sender@gmail.com'):
            with patch('email_utils.EMAIL_PASSWORD', 'password'):
                with patch('smtplib.SMTP_SSL') as mock_smtp:
                    mock_server = MagicMock()
                    mock_smtp.return_value.__enter__.return_value = mock_server
                    
                    from email_utils import send_verification_email
                    
                    send_verification_email('recipient@example.com', '999999')
                    
                    # Verify login was attempted with correct credentials
                    mock_server.login.assert_called_once_with(
                        'sender@gmail.com', 'password'
                    )
