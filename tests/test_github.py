"""
Tests for GitHub repository operations.
"""

import pytest
from unittest.mock import MagicMock, patch
from src.github_ops.repository import GitHubManager

class TestGitHubManager:
    """Test GitHub manager functionality."""
    
    def test_init(self, mock_github):
        """Test GitHubManager initialization."""
        manager = GitHubManager()
        assert manager.github is not None
        assert manager.username is not None
    
    @patch('src.github_ops.repository.Config')
    def test_create_repository_success(self, mock_config, mock_github):
        """Test successful repository creation."""
        # Setup mocks
        mock_config.GITHUB_TOKEN = 'test_token'
        mock_config.GITHUB_USERNAME = 'test_user'
        
        mock_repo = MagicMock()
        mock_repo.html_url = 'https://github.com/test_user/test-repo'
        mock_repo.name = 'test-repo'
        
        mock_commit = MagicMock()
        mock_commit.sha = 'abc123'
        mock_repo.get_commits.return_value = [mock_commit]
        
        mock_user = MagicMock()
        mock_user.create_repo.return_value = mock_repo
        
        mock_github_instance = MagicMock()
        mock_github_instance.get_user.return_value = mock_user
        mock_github.return_value = mock_github_instance
        
        # Test
        manager = GitHubManager()
        manager.user = mock_user
        
        files = {
            'index.html': '<html><body>Test</body></html>',
            'README.md': '# Test Repo'
        }
        
        with patch.object(manager, '_add_files_to_repo'), \
             patch.object(manager, '_enable_github_pages'):
            
            result = manager.create_repository('test-repo', files)
            
            assert result['success'] is True
            assert result['repo_url'] == 'https://github.com/test_user/test-repo'
            assert result['commit_sha'] == 'abc123'
            assert result['pages_url'] == 'https://test_user.github.io/test-repo/'
    
    def test_create_repository_error(self, mock_github):
        """Test repository creation error handling."""
        mock_user = MagicMock()
        mock_user.create_repo.side_effect = Exception("API Error")
        
        mock_github_instance = MagicMock()
        mock_github_instance.get_user.return_value = mock_user
        mock_github.return_value = mock_github_instance
        
        manager = GitHubManager()
        manager.user = mock_user
        
        result = manager.create_repository('test-repo', {})
        
        assert result['success'] is False
        assert 'API Error' in result['error']
    
    def test_repository_exists(self, mock_github):
        """Test repository existence check."""
        mock_user = MagicMock()
        mock_user.get_repo.return_value = MagicMock()  # Repo exists
        
        manager = GitHubManager()
        manager.user = mock_user
        
        assert manager.repository_exists('existing-repo') is True
        
        # Test non-existent repo
        mock_user.get_repo.side_effect = Exception("Not found")
        assert manager.repository_exists('non-existent') is False