"""
Tests for LLM code generation.
"""

import pytest
from unittest.mock import patch, MagicMock
from src.llm.generator import CodeGenerator

class TestCodeGenerator:
    """Test LLM code generation functionality."""
    
    def test_init(self):
        """Test CodeGenerator initialization."""
        with patch('src.llm.generator.Config') as mock_config:
            mock_config.LLM_API_KEY = 'test_key'
            mock_config.LLM_MODEL = 'gpt-4'
            
            generator = CodeGenerator()
            assert generator.model == 'gpt-4'
    
    @patch('src.llm.generator.requests')
    def test_generate_app_success(self, mock_requests):
        """Test successful app generation."""
        # Setup mock response for Hugging Face API
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = [{'generated_text': '''```html:index.html
<!DOCTYPE html>
<html>
<head>
    <title>Test App</title>
</head>
<body>
    <h1>Hello World</h1>
    <div id="total-sales">100</div>
</body>
</html>
```

```css:style.css
body { font-family: Arial, sans-serif; }
h1 { color: blue; }
```'''}]
        
        mock_requests.post.return_value = mock_response
        
        # Test
        generator = CodeGenerator()
        
        result = generator.generate_app(
            brief="Create a simple web page",
            checks=["Page has h1 element", "Total sales displayed"],
            attachments={},
            task_id="test-task"
        )
        
        assert result['success'] is True
        assert 'files' in result
        assert 'index.html' in result['files']
        assert 'style.css' in result['files']
        assert 'LICENSE' in result['files']
        assert 'README.md' in result['files']
    
    @patch('src.llm.generator.requests')
    def test_generate_app_error(self, mock_requests):
        """Test app generation error handling."""
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_response.text = "API Error"
        mock_requests.post.return_value = mock_response
        
        generator = CodeGenerator()
        
        result = generator.generate_app(
            brief="Create a web page",
            checks=[],
            attachments={},
            task_id="test-task"
        )
        
        assert result['success'] is False
        assert 'API Error' in result['error'] or 'Hugging Face API error' in result['error']
    
    def test_parse_generated_files(self):
        """Test parsing of generated files from LLM response."""
        generator = CodeGenerator()
        
        content = '''```html:index.html
<html><body>Test</body></html>
```

```css:style.css
body { margin: 0; }
```

Some other text here.'''
        
        files = generator._parse_generated_files(content, {})
        
        assert 'index.html' in files
        assert 'style.css' in files
        assert files['index.html'] == '<html><body>Test</body></html>'
        assert files['style.css'] == 'body { margin: 0; }'
    
    def test_parse_generated_files_with_attachments(self):
        """Test parsing files with attachments included."""
        generator = CodeGenerator()
        
        content = '''```html:index.html
<html><body>Test</body></html>
```'''
        
        attachments = {
            'data.csv': {
                'content': 'name,value\ntest,123',
                'type': 'text/csv'
            }
        }
        
        files = generator._parse_generated_files(content, attachments)
        
        assert 'index.html' in files
        assert 'data.csv' in files
        assert files['data.csv'] == 'name,value\ntest,123'
    
    def test_add_required_files(self):
        """Test addition of required files."""
        generator = CodeGenerator()
        
        required_files = generator._add_required_files('test-task-001')
        
        assert 'LICENSE' in required_files
        assert 'README.md' in required_files
        assert 'MIT License' in required_files['LICENSE']
        assert 'test-task-001' in required_files['README.md']