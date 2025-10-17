"""
GitHub repository management for creating and deploying applications.
"""

import logging
from github import Github
from typing import Dict, Any
import time
from config.settings import Config

logger = logging.getLogger(__name__)

class GitHubManager:
    """Manages GitHub repository operations."""
    
    def __init__(self):
        """Initialize GitHub client."""
        self.github = Github(Config.GITHUB_TOKEN)
        self.username = Config.GITHUB_USERNAME
        self.user = self.github.get_user()
    
    def create_repository(self, name: str, files: Dict[str, str], enable_pages: bool = True) -> Dict[str, Any]:
        """
        Create a new GitHub repository with the provided files.
        
        Args:
            name: Repository name
            files: Dictionary mapping file paths to their content
            enable_pages: Whether to enable GitHub Pages
            
        Returns:
            Dictionary with success status and repository information
        """
        try:
            logger.info(f"Creating repository: {name}")
            
            # Create the repository
            repo = self.user.create_repo(
                name=name,
                description=f"Generated application - {name}",
                private=False,  # Must be public for GitHub Pages
                auto_init=False  # We'll add our own files
            )
            
            # Add files to repository
            commit_message = "Initial commit: Generated application"
            self._add_files_to_repo(repo, files, commit_message)
            
            # Get the latest commit SHA
            commits = repo.get_commits()
            latest_commit_sha = commits[0].sha
            
            repo_url = repo.html_url
            pages_url = f"https://{self.username}.github.io/{name}/"
            
            # Enable GitHub Pages if requested
            if enable_pages:
                self._enable_github_pages(repo)
                # Wait a moment for Pages to be set up
                time.sleep(2)
            
            logger.info(f"Repository created successfully: {repo_url}")
            
            return {
                'success': True,
                'repo_url': repo_url,
                'commit_sha': latest_commit_sha,
                'pages_url': pages_url,
                'repository': repo
            }
            
        except Exception as e:
            logger.exception(f"Error creating repository {name}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def update_repository(self, repo_name: str, files: Dict[str, str], commit_message: str) -> Dict[str, Any]:
        """
        Update an existing repository with new files.
        
        Args:
            repo_name: Name of the repository to update
            files: Dictionary mapping file paths to their content
            commit_message: Commit message for the update
            
        Returns:
            Dictionary with success status and commit information
        """
        try:
            logger.info(f"Updating repository: {repo_name}")
            
            # Get the repository
            repo = self.user.get_repo(repo_name)
            
            # Update files
            self._update_files_in_repo(repo, files, commit_message)
            
            # Get the latest commit SHA
            commits = repo.get_commits()
            latest_commit_sha = commits[0].sha
            
            logger.info(f"Repository updated successfully: {repo_name}")
            
            return {
                'success': True,
                'commit_sha': latest_commit_sha,
                'repo_url': repo.html_url,
                'pages_url': f"https://{self.username}.github.io/{repo_name}/"
            }
            
        except Exception as e:
            logger.exception(f"Error updating repository {repo_name}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _add_files_to_repo(self, repo, files: Dict[str, str], commit_message: str):
        """
        Add multiple files to a repository in a single commit.
        
        Args:
            repo: GitHub repository object
            files: Dictionary mapping file paths to their content
            commit_message: Commit message
        """
        # Get the main branch (usually 'main' or 'master')
        try:
            main_branch = repo.get_branch("main")
        except:
            try:
                main_branch = repo.get_branch("master")
            except:
                # If no default branch exists, we'll create the first commit
                # Create initial commit with first file
                first_file = list(files.items())[0]
                repo.create_file(
                    first_file[0],
                    "Initial commit",
                    first_file[1],
                    branch="main"
                )
                main_branch = repo.get_branch("main")
                files = dict(list(files.items())[1:])  # Remove first file from remaining files
        
        if not files:  # If all files were added in initial commit
            return
        
        # Get the latest commit
        latest_commit = repo.get_git_commit(main_branch.commit.sha)
        
        # Create blobs for all files
        blobs = {}
        for file_path, content in files.items():
            blob = repo.create_git_blob(content, "utf-8")
            blobs[file_path] = blob
        
        # Get base tree
        base_tree = latest_commit.tree
        
        # Create tree elements
        tree_elements = []
        for file_path, blob in blobs.items():
            tree_elements.append({
                "path": file_path,
                "mode": "100644",  # Regular file
                "type": "blob",
                "sha": blob.sha
            })
        
        # Create new tree
        new_tree = repo.create_git_tree(tree_elements, base_tree)
        
        # Create commit
        new_commit = repo.create_git_commit(
            commit_message,
            new_tree,
            [latest_commit]
        )
        
        # Update main branch reference
        ref = repo.get_git_ref("heads/main")
        ref.edit(new_commit.sha)
    
    def _update_files_in_repo(self, repo, files: Dict[str, str], commit_message: str):
        """
        Update files in an existing repository.
        
        Args:
            repo: GitHub repository object
            files: Dictionary mapping file paths to their content
            commit_message: Commit message
        """
        for file_path, content in files.items():
            try:
                # Try to get existing file
                existing_file = repo.get_contents(file_path)
                # Update existing file
                repo.update_file(
                    file_path,
                    commit_message,
                    content,
                    existing_file.sha
                )
            except:
                # File doesn't exist, create it
                repo.create_file(
                    file_path,
                    commit_message,
                    content
                )
    
    def _enable_github_pages(self, repo):
        """
        Enable GitHub Pages for a repository.
        
        Args:
            repo: GitHub repository object
        """
        try:
            # GitHub Pages API endpoint
            pages_config = {
                "source": {
                    "branch": "main",
                    "path": "/"
                }
            }
            
            # Use the REST API to enable pages
            # Note: PyGithub might not have full Pages API support
            # This is a workaround using the underlying requests session
            url = f"{repo.url}/pages"
            headers = {
                "Accept": "application/vnd.github.v3+json",
                "Authorization": f"token {Config.GITHUB_TOKEN}"
            }
            
            import requests
            response = requests.post(url, json=pages_config, headers=headers)
            
            if response.status_code in [201, 409]:  # Created or already exists
                logger.info(f"GitHub Pages enabled for {repo.name}")
            else:
                logger.warning(f"Failed to enable GitHub Pages: {response.status_code} - {response.text}")
                
        except Exception as e:
            logger.warning(f"Could not enable GitHub Pages: {e}")
            # Don't fail the entire operation if Pages setup fails
    
    def repository_exists(self, name: str) -> bool:
        """
        Check if a repository with the given name exists.
        
        Args:
            name: Repository name to check
            
        Returns:
            True if repository exists, False otherwise
        """
        try:
            self.user.get_repo(name)
            return True
        except:
            return False