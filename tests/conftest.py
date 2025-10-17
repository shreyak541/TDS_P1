"""
Test configuration and fixtures.
"""

import pytest
import os
import tempfile
from unittest.mock import MagicMock, patch
from src.main import create_app

@pytest.fixture
def app():
    """Create test Flask app."""
    # Set test environment variables
    os.environ.update({
        'SECRET_KEY': 'my_secret_key_for_testing_123',  # Match sample_task_data
        'GITHUB_TOKEN': 'test_token',
        'GITHUB_USERNAME': 'test_user',
        'LLM_API_KEY': 'test_api_key',
        'DEBUG': 'true'
    })
    
    app = create_app()
    app.config['TESTING'] = True
    return app

@pytest.fixture
def client(app):
    """Create test client."""
    return app.test_client()

@pytest.fixture
def sample_task_data():
    """Sample task data for testing."""
    return {
        "email": "test@example.com",
        "secret": "my_secret_key_for_testing_123",  # Match the .env SECRET_KEY
        "task": "test-task-001",
        "round": 1,
        "nonce": "test-nonce-123",
        "brief": "Create a simple HTML page with a heading.",
        "checks": [
            "Repo has MIT license",
            "README.md is professional",
            "Page has h1 element"
        ],
        "evaluation_url": "https://example.com/evaluate",
        "attachments": []
    }

@pytest.fixture
def mock_github():
    """Mock GitHub API."""
    with patch('src.github_ops.repository.Github') as mock:
        yield mock

@pytest.fixture 
def mock_openai():
    """Mock OpenAI API."""
    with patch('src.llm.generator.openai') as mock:
        mock.ChatCompletion.create.return_value = MagicMock(
            choices=[MagicMock(message=MagicMock(content='''```html:index.html
<!DOCTYPE html>
<html>
<head>
    <title>Test App</title>
</head>
<body>
    <h1>Hello World</h1>
</body>
</html>
```'''))]
        )
        yield mock

@pytest.fixture
def mock_requests():
    """Mock requests for evaluation notifications."""
    with patch('src.evaluation.notifier.requests') as mock:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = "OK"
        mock.Session.return_value.post.return_value = mock_response
        yield mock