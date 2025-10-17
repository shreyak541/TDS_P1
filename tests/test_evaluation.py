"""
Tests for evaluation notification functionality.
"""

import pytest
from unittest.mock import MagicMock, patch
import requests
from src.evaluation.notifier import EvaluationNotifier

class TestEvaluationNotifier:
    """Test evaluation notification functionality."""
    
    def test_init(self):
        """Test EvaluationNotifier initialization."""
        notifier = EvaluationNotifier()
        assert notifier.session is not None
        assert 'application/json' in notifier.session.headers['Content-Type']
    
    @patch('src.evaluation.notifier.requests.Session')
    def test_notify_success(self, mock_session_class):
        """Test successful notification."""
        # Setup mock
        mock_session = MagicMock()
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = "OK"
        mock_session.post.return_value = mock_response
        mock_session_class.return_value = mock_session
        
        # Test
        notifier = EvaluationNotifier()
        notifier.session = mock_session
        
        data = {
            'email': 'test@example.com',
            'task': 'test-task',
            'repo_url': 'https://github.com/user/repo'
        }
        
        result = notifier.notify('https://example.com/eval', data)
        
        assert result['success'] is True
        assert result['status_code'] == 200
        mock_session.post.assert_called_once()
    
    @patch('src.evaluation.notifier.requests.Session')
    def test_notify_client_error(self, mock_session_class):
        """Test notification with client error (4xx)."""
        mock_session = MagicMock()
        mock_response = MagicMock()
        mock_response.status_code = 400
        mock_response.text = "Bad Request"
        mock_session.post.return_value = mock_response
        mock_session_class.return_value = mock_session
        
        notifier = EvaluationNotifier()
        notifier.session = mock_session
        
        result = notifier.notify('https://example.com/eval', {})
        
        assert result['success'] is False
        assert result['status_code'] == 400
        assert 'Client error' in result['error']
        assert result['retry_exhausted'] is False
    
    @patch('src.evaluation.notifier.requests.Session')
    @patch('src.evaluation.notifier.time.sleep')  # Mock sleep to speed up test
    def test_notify_server_error_with_retry(self, mock_sleep, mock_session_class):
        """Test notification with server error and retry logic."""
        mock_session = MagicMock()
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_response.text = "Server Error"
        mock_session.post.return_value = mock_response
        mock_session_class.return_value = mock_session
        
        notifier = EvaluationNotifier()
        notifier.session = mock_session
        
        result = notifier.notify('https://example.com/eval', {}, max_retries=3)
        
        assert result['success'] is False
        assert result['status_code'] == 500
        assert 'Server error' in result['error']
        assert result['retry_exhausted'] is True
        assert mock_session.post.call_count == 3  # Should retry 3 times
    
    @patch('src.evaluation.notifier.requests.Session')
    def test_notify_timeout_error(self, mock_session_class):
        """Test notification with timeout error."""
        mock_session = MagicMock()
        mock_session.post.side_effect = requests.exceptions.Timeout()
        mock_session_class.return_value = mock_session
        
        notifier = EvaluationNotifier()
        notifier.session = mock_session
        
        result = notifier.notify('https://example.com/eval', {}, max_retries=1)
        
        assert result['success'] is False
        assert 'Timeout' in result['error']
        assert result['retry_exhausted'] is True
    
    @patch('src.evaluation.notifier.requests.Session')
    def test_notify_connection_error(self, mock_session_class):
        """Test notification with connection error."""
        mock_session = MagicMock()
        mock_session.post.side_effect = requests.exceptions.ConnectionError()
        mock_session_class.return_value = mock_session
        
        notifier = EvaluationNotifier()
        notifier.session = mock_session
        
        result = notifier.notify('https://example.com/eval', {}, max_retries=1)
        
        assert result['success'] is False
        assert 'Connection error' in result['error']
        assert result['retry_exhausted'] is True
    
    def test_validate_url(self):
        """Test URL validation."""
        notifier = EvaluationNotifier()
        
        # Valid URLs
        assert notifier.validate_url('https://example.com/path') is True
        assert notifier.validate_url('http://localhost:8000/api') is True
        
        # Invalid URLs
        assert notifier.validate_url('not-a-url') is False
        assert notifier.validate_url('ftp://example.com') is False
        assert notifier.validate_url('') is False