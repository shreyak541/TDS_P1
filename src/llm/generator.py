"""
LLM-powered code generator for creating applications based on briefs.
"""

import logging
import requests
import json
from typing import Dict, Any, List
from config.settings import Config

logger = logging.getLogger(__name__)

class CodeGenerator:
    """Generates application code using LLM based on requirements."""
    
    def __init__(self):
        """Initialize the code generator with the configured LLM provider."""
        self.api_key = Config.LLM_API_KEY
        self.model = Config.LLM_MODEL
        self.provider = getattr(Config, 'LLM_PROVIDER', 'openai')
        
        if self.provider == 'huggingface':
            self.base_url = "https://api-inference.huggingface.co/models/"
        else:
            # Keep OpenAI as fallback
            import openai
            openai.api_key = self.api_key
    
    def generate_app(self, brief: str, checks: List[str], attachments: Dict[str, Any], task_id: str) -> Dict[str, Any]:
        """
        Generate a complete application based on the brief and requirements.
        
        Args:
            brief: Description of what the app should do
            checks: List of evaluation checks the app must pass
            attachments: Dictionary of attachment files and their content
            task_id: Unique task identifier
            
        Returns:
            Dictionary with success status and generated files
        """
        try:
            logger.info(f"Generating code for task {task_id} using {self.provider}")
            
            # Create the system prompt
            system_prompt = self._create_system_prompt()
            
            # Create the user prompt with requirements
            user_prompt = self._create_user_prompt(brief, checks, attachments, task_id)
            
            # Generate code using the configured provider
            if self.provider == 'huggingface':
                generated_content = self._generate_with_huggingface(system_prompt, user_prompt)
            else:
                generated_content = self._generate_with_openai(system_prompt, user_prompt)
            
            # Parse the generated response
            files = self._parse_generated_files(generated_content, attachments)
            
            # Add required files
            files.update(self._add_required_files(task_id))
            
            logger.info(f"Successfully generated {len(files)} files for task {task_id}")
            return {
                'success': True,
                'files': files
            }
            
        except Exception as e:
            logger.exception(f"Error generating code for task {task_id}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _generate_with_huggingface(self, system_prompt: str, user_prompt: str) -> str:
        """Generate code using Hugging Face Inference API."""
        # Combine prompts for Hugging Face
        full_prompt = f"{system_prompt}\n\nUser Request: {user_prompt}"
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "inputs": full_prompt,
            "parameters": {
                "max_new_tokens": 2000,
                "temperature": 0.3,
                "return_full_text": False
            }
        }
        
        response = requests.post(
            f"{self.base_url}{self.model}",
            headers=headers,
            json=payload,
            timeout=60
        )
        
        if response.status_code == 200:
            result = response.json()
            if isinstance(result, list) and len(result) > 0:
                return result[0].get('generated_text', '')
            elif isinstance(result, dict):
                return result.get('generated_text', '')
            else:
                return str(result)
        else:
            raise Exception(f"Hugging Face API error: {response.status_code} - {response.text}")
    
    def _generate_with_openai(self, system_prompt: str, user_prompt: str) -> str:
        """Generate code using OpenAI API."""
        import openai
        
        response = openai.ChatCompletion.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.2,
            max_tokens=4000
        )
        
        return response.choices[0].message.content
    
    def _create_system_prompt(self) -> str:
        """Create the system prompt for the LLM."""
        return """You are an expert web developer tasked with creating minimal, functional web applications.

Your task is to generate complete, working HTML/CSS/JavaScript applications based on the given brief and requirements.

Guidelines:
1. Create a single-page application unless specified otherwise
2. Use modern web standards and best practices
3. Include all necessary HTML, CSS, and JavaScript in appropriate files
4. Ensure the app works without external dependencies unless specifically required
5. Make the code clean, readable, and well-commented
6. Handle edge cases and errors gracefully
7. Focus on functionality over complex styling

Output format:
Provide your response in the following format:

```html:index.html
[HTML content here]
```

```css:style.css
[CSS content here]
```

```js:script.js
[JavaScript content here]
```

Only include files that are actually needed. If the app can work with just HTML and inline CSS/JS, that's fine too."""
    
    def _create_user_prompt(self, brief: str, checks: List[str], attachments: Dict[str, Any], task_id: str) -> str:
        """Create the user prompt with specific requirements."""
        prompt = f"""Create a web application with the following requirements:

BRIEF: {brief}

EVALUATION CHECKS:
The application must pass these automated checks:"""
        
        for i, check in enumerate(checks, 1):
            prompt += f"\n{i}. {check}"
        
        if attachments:
            prompt += "\n\nATTACHMENTS:"
            for name, attachment in attachments.items():
                content_preview = attachment['content'][:200] + "..." if len(attachment['content']) > 200 else attachment['content']
                prompt += f"\n- {name} ({attachment['type']}):\n{content_preview}"
        
        prompt += f"\n\nTASK ID: {task_id}"
        prompt += "\n\nPlease generate a complete, functional web application that meets all the requirements and passes all the evaluation checks."
        
        return prompt
    
    def _parse_generated_files(self, content: str, attachments: Dict[str, Any]) -> Dict[str, str]:
        """
        Parse the LLM response to extract individual files.
        
        Args:
            content: The generated content from LLM
            attachments: Attachment files to potentially include
            
        Returns:
            Dictionary mapping file paths to their content
        """
        files = {}
        
        # Split content by code blocks
        lines = content.split('\n')
        current_file = None
        current_content = []
        
        for line in lines:
            if line.strip().startswith('```') and ':' in line:
                # Save previous file if exists
                if current_file and current_content:
                    files[current_file] = '\n'.join(current_content)
                
                # Start new file
                current_file = line.strip().split(':')[1]
                current_content = []
                
            elif line.strip() == '```' and current_file:
                # End current file
                if current_content:
                    files[current_file] = '\n'.join(current_content)
                current_file = None
                current_content = []
                
            elif current_file:
                current_content.append(line)
        
        # Handle last file
        if current_file and current_content:
            files[current_file] = '\n'.join(current_content)
        
        # If no files were parsed, assume the entire content is HTML
        if not files and content.strip():
            files['index.html'] = content.strip()
        
        # Add attachment files to the project
        for name, attachment in attachments.items():
            files[name] = attachment['content']
        
        return files
    
    def _add_required_files(self, task_id: str) -> Dict[str, str]:
        """
        Add required files like LICENSE and README.md.
        
        Args:
            task_id: The task identifier
            
        Returns:
            Dictionary with required files
        """
        files = {}
        
        # MIT License
        files['LICENSE'] = """MIT License

Copyright (c) 2025 LLM Code Deployment Project

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE."""
        
        # README.md
        files['README.md'] = f"""# {task_id.title().replace('-', ' ')}

This is an automatically generated web application created as part of the LLM Code Deployment project.

## Summary

This application was generated based on specific requirements and automated evaluation criteria.

## Setup

1. Open `index.html` in a web browser
2. The application should work immediately without additional setup

## Usage

The application is a single-page web application. Simply open the HTML file in any modern web browser.

## Code Explanation

- `index.html`: Main application structure and content
- `style.css`: Styling and layout (if present)  
- `script.js`: Application logic and interactivity (if present)

The code was automatically generated using AI to meet specific functional requirements and pass automated testing criteria.

## License

MIT License - see LICENSE file for details.

---

*Generated on {task_id} by LLM Code Deployment System*"""
        
        return files