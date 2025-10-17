"""
Evaluation endpoint notification with retry logic.
"""

import logging
import requests
import time
from typing import Dict, Any

logger = logging.getLogger(__name__)

class EvaluationNotifier:
    """Handles notifications to evaluation endpoints."""
    
    def __init__(self):
        """Initialize the notifier."""
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/json',
            'User-Agent': 'LLM-Code-Deployment/1.0'
        })
    
    def notify(self, evaluation_url: str, data: Dict[str, Any], max_retries: int = 5) -> Dict[str, Any]:
        """
        Send notification to evaluation endpoint with exponential backoff retry.
        
        Args:
            evaluation_url: URL to send the notification to
            data: Data to send in the POST request
            max_retries: Maximum number of retry attempts
            
        Returns:
            Dictionary with success status and response information
        """
        try:
            logger.info(f"Sending notification to {evaluation_url}")
            
            for attempt in range(max_retries):
                try:
                    # Calculate delay for exponential backoff: 1, 2, 4, 8, 16 seconds
                    if attempt > 0:
                        delay = 2 ** (attempt - 1)
                        logger.info(f"Retrying notification in {delay} seconds (attempt {attempt + 1}/{max_retries})")
                        time.sleep(delay)
                    
                    # Send POST request
                    response = self.session.post(
                        evaluation_url,
                        json=data,
                        timeout=30  # 30 second timeout
                    )
                    
                    # Check for successful response
                    if response.status_code == 200:
                        logger.info(f"Notification sent successfully to {evaluation_url}")
                        return {
                            'success': True,
                            'status_code': response.status_code,
                            'response': response.text
                        }
                    else:
                        logger.warning(f"Notification failed with status {response.status_code}: {response.text}")
                        
                        # Don't retry for client errors (4xx)
                        if 400 <= response.status_code < 500:
                            return {
                                'success': False,
                                'error': f"Client error {response.status_code}: {response.text}",
                                'status_code': response.status_code,
                                'retry_exhausted': False
                            }
                        
                        # Retry for server errors (5xx) and other issues
                        if attempt == max_retries - 1:
                            return {
                                'success': False,
                                'error': f"Server error {response.status_code} after {max_retries} attempts: {response.text}",
                                'status_code': response.status_code,
                                'retry_exhausted': True
                            }
                
                except requests.exceptions.Timeout:
                    logger.warning(f"Timeout sending notification to {evaluation_url} (attempt {attempt + 1})")
                    if attempt == max_retries - 1:
                        return {
                            'success': False,
                            'error': f"Timeout after {max_retries} attempts",
                            'retry_exhausted': True
                        }
                
                except requests.exceptions.ConnectionError:
                    logger.warning(f"Connection error sending notification to {evaluation_url} (attempt {attempt + 1})")
                    if attempt == max_retries - 1:
                        return {
                            'success': False,
                            'error': f"Connection error after {max_retries} attempts",
                            'retry_exhausted': True
                        }
                
                except requests.exceptions.RequestException as e:
                    logger.warning(f"Request error sending notification: {e} (attempt {attempt + 1})")
                    if attempt == max_retries - 1:
                        return {
                            'success': False,
                            'error': f"Request error after {max_retries} attempts: {str(e)}",
                            'retry_exhausted': True
                        }
            
            # This shouldn't be reached, but just in case
            return {
                'success': False,
                'error': f"Failed after {max_retries} attempts",
                'retry_exhausted': True
            }
            
        except Exception as e:
            logger.exception("Unexpected error in notification")
            return {
                'success': False,
                'error': f"Unexpected error: {str(e)}"
            }
    
    def validate_url(self, url: str) -> bool:
        """
        Validate that the URL is properly formatted.
        
        Args:
            url: URL to validate
            
        Returns:
            True if valid, False otherwise
        """
        try:
            import urllib.parse
            result = urllib.parse.urlparse(url)
            return all([result.scheme, result.netloc]) and result.scheme in ['http', 'https']
        except:
            return False