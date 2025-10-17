"""
Test script to demonstrate the LLM Code Deployment system.
"""

import json
import requests
import time

def test_health_endpoint():
    """Test the health endpoint."""
    try:
        response = requests.get("http://127.0.0.1:8000/health", timeout=10)
        print(f"Health Check - Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Health check failed: {e}")
        return False

def test_deploy_endpoint():
    """Test the deploy endpoint with a sample task."""
    sample_task = {
        "email": "student@example.com",
        "secret": "my_secret_key_for_testing_123",
        "task": f"test-task-{int(time.time())}",
        "round": 1,
        "nonce": f"test-nonce-{int(time.time())}",
        "brief": "Create a simple HTML page that displays 'Hello World' in an h1 tag with blue text color.",
        "checks": [
            "Repo has MIT license",
            "README.md is professional",
            "Page displays 'Hello World' in h1 tag",
            "Text color is blue"
        ],
        "evaluation_url": "https://httpbin.org/post",  # Test endpoint that accepts any POST
        "attachments": []
    }
    
    try:
        print("\nTesting Deploy Endpoint...")
        print(f"Task: {sample_task['task']}")
        print(f"Brief: {sample_task['brief']}")
        
        response = requests.post(
            "http://127.0.0.1:8000/api/deploy",
            json=sample_task,
            headers={'Content-Type': 'application/json'},
            timeout=120  # Longer timeout for code generation
        )
        
        print(f"Deploy Status: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Deployment successful!")
            return True
        else:
            print("❌ Deployment failed")
            return False
            
    except Exception as e:
        print(f"Deploy test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("🚀 Testing LLM Code Deployment System")
    print("=" * 50)
    
    # Test health endpoint
    if test_health_endpoint():
        print("✅ Health check passed")
    else:
        print("❌ Health check failed")
        return
    
    # Note: Deploy test would require actual API keys
    print("\n📝 Deploy endpoint test requires:")
    print("- Valid GITHUB_TOKEN in .env")
    print("- Valid LLM_API_KEY in .env") 
    print("- Valid GITHUB_USERNAME in .env")
    print("\n🔧 To test deployment, update .env with real credentials and run:")
    print("python test_deployment.py --deploy")

if __name__ == "__main__":
    main()