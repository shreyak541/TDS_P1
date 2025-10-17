"""
Tests for API endpoints.
"""

import json
import pytest
from unittest.mock import patch, MagicMock

def test_health_endpoint(client):
    """Test health check endpoint."""
    response = client.get('/health')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['status'] == 'healthy'
    assert data['service'] == 'llm-code-deployment'

def test_deploy_endpoint_missing_content_type(client):
    """Test deploy endpoint with missing content type."""
    response = client.post('/api/deploy', data='{"test": "data"}')
    assert response.status_code == 400
    data = json.loads(response.data)
    assert 'Content-Type must be application/json' in data['error']

def test_deploy_endpoint_missing_fields(client):
    """Test deploy endpoint with missing required fields."""
    incomplete_data = {
        "email": "test@example.com",
        "secret": "test_secret"
        # Missing other required fields
    }
    
    response = client.post('/api/deploy', json=incomplete_data)
    assert response.status_code == 400
    data = json.loads(response.data)
    assert 'Missing required fields' in data['error']
    assert 'missing_fields' in data

def test_deploy_endpoint_invalid_secret(client):
    """Test deploy endpoint with invalid secret."""
    task_data = {
        "email": "test@example.com",
        "secret": "wrong_secret",
        "task": "test-task",
        "round": 1,
        "nonce": "test-nonce",
        "brief": "Test brief",
        "checks": ["Test check"],
        "evaluation_url": "https://example.com/eval"
    }
    
    response = client.post('/api/deploy', json=task_data)
    assert response.status_code == 401
    data = json.loads(response.data)
    assert 'Invalid secret' in data['error']

@patch('src.api.handlers.TaskHandler.process_task')
def test_deploy_endpoint_success(mock_process_task, client, sample_task_data):
    """Test successful deploy endpoint."""
    mock_process_task.return_value = {'success': True}
    
    response = client.post('/api/deploy', json=sample_task_data)
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['status'] == 'success'
    assert data['task_id'] == sample_task_data['task']
    assert data['round'] == sample_task_data['round']

@patch('src.api.handlers.TaskHandler.process_task')
def test_deploy_endpoint_processing_error(mock_process_task, client, sample_task_data):
    """Test deploy endpoint with processing error."""
    mock_process_task.return_value = {
        'success': False,
        'error': 'Test processing error'
    }
    
    response = client.post('/api/deploy', json=sample_task_data)
    assert response.status_code == 500
    data = json.loads(response.data)
    assert data['status'] == 'error'
    assert 'Test processing error' in data['message']

def test_404_handler(client):
    """Test 404 error handler."""
    response = client.get('/nonexistent')
    assert response.status_code == 404
    data = json.loads(response.data)
    assert 'Endpoint not found' in data['error']