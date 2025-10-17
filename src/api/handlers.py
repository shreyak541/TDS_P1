"""
Task handler for processing deployment requests.
"""

import logging
import asyncio
from typing import Dict, Any, Optional
from datetime import datetime
import json
import base64

from src.llm.generator import CodeGenerator
from src.github_ops.repository import GitHubManager
from src.evaluation.notifier import EvaluationNotifier

logger = logging.getLogger(__name__)

class TaskHandler:
    """Handles processing of deployment tasks."""
    
    def __init__(self):
        self.code_generator = CodeGenerator()
        self.github_manager = GitHubManager()
        self.evaluation_notifier = EvaluationNotifier()
    
    def process_task(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process a deployment task.
        
        Args:
            task_data: Dictionary containing task information
            
        Returns:
            Dictionary with success status and any error information
        """
        try:
            logger.info(f"Processing task {task_data['task']} round {task_data['round']} for {task_data['email']}")
            
            # Extract task information
            email = task_data['email']
            task_id = task_data['task']
            round_num = task_data['round']
            brief = task_data['brief']
            checks = task_data['checks']
            attachments = task_data.get('attachments', [])
            evaluation_url = task_data['evaluation_url']
            nonce = task_data['nonce']
            
            # Process attachments
            processed_attachments = self._process_attachments(attachments)
            
            # Generate application code
            logger.info("Generating application code...")
            generated_code = self.code_generator.generate_app(
                brief=brief,
                checks=checks,
                attachments=processed_attachments,
                task_id=task_id
            )
            
            if not generated_code['success']:
                return {
                    'success': False,
                    'error': f"Code generation failed: {generated_code['error']}"
                }
            
            # Create GitHub repository
            logger.info("Creating GitHub repository...")
            repo_name = self._generate_repo_name(task_id)
            repo_result = self.github_manager.create_repository(
                name=repo_name,
                files=generated_code['files'],
                enable_pages=True
            )
            
            if not repo_result['success']:
                return {
                    'success': False,
                    'error': f"Repository creation failed: {repo_result['error']}"
                }
            
            # Notify evaluation endpoint
            logger.info("Notifying evaluation endpoint...")
            notification_data = {
                'email': email,
                'task': task_id,
                'round': round_num,
                'nonce': nonce,
                'repo_url': repo_result['repo_url'],
                'commit_sha': repo_result['commit_sha'],
                'pages_url': repo_result['pages_url']
            }
            
            notification_result = self.evaluation_notifier.notify(
                evaluation_url,
                notification_data
            )
            
            if not notification_result['success']:
                logger.warning(f"Evaluation notification failed: {notification_result['error']}")
                # Don't fail the entire task if notification fails
            
            logger.info(f"Task {task_id} completed successfully")
            return {
                'success': True,
                'repo_url': repo_result['repo_url'],
                'pages_url': repo_result['pages_url'],
                'commit_sha': repo_result['commit_sha']
            }
            
        except Exception as e:
            logger.exception(f"Error processing task {task_data.get('task', 'unknown')}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _process_attachments(self, attachments: list) -> Dict[str, Any]:
        """
        Process attachment data URIs into usable content.
        
        Args:
            attachments: List of attachment dictionaries with name and url
            
        Returns:
            Dictionary mapping attachment names to their decoded content
        """
        processed = {}
        
        for attachment in attachments:
            name = attachment.get('name')
            url = attachment.get('url', '')
            
            if not name or not url:
                continue
            
            try:
                # Parse data URI: data:type/subtype;base64,data
                if url.startswith('data:'):
                    header, data = url.split(',', 1)
                    if 'base64' in header:
                        content = base64.b64decode(data).decode('utf-8')
                    else:
                        content = data
                    
                    processed[name] = {
                        'content': content,
                        'type': header.split(';')[0].replace('data:', '')
                    }
                    
            except Exception as e:
                logger.warning(f"Failed to process attachment {name}: {e}")
                continue
        
        return processed
    
    def _generate_repo_name(self, task_id: str) -> str:
        """
        Generate a unique repository name based on task ID and timestamp.
        
        Args:
            task_id: The task identifier
            
        Returns:
            Repository name string
        """
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        # Clean task_id for GitHub repo naming
        clean_task_id = task_id.replace('_', '-').lower()
        return f"{clean_task_id}-{timestamp}"