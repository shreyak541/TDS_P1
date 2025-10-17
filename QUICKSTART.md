# 🚀 Quick Start Guide - LLM Code Deployment

## ⚡ 1-Minute Setup

### Prerequisites
- Python 3.8+ installed
- Git installed (for GitHub operations)
- Internet connection

### Setup Commands
```bash
# Windows
.\setup.bat

# Linux/Mac  
chmod +x setup.sh && ./setup.sh
```

## 🔧 Configure Environment

Edit `.env` file with your credentials:
```bash
SECRET_KEY=your_unique_secret_key_123
GITHUB_TOKEN=ghp_your_github_personal_access_token  
GITHUB_USERNAME=your_github_username
LLM_API_KEY=sk-your_openai_api_key_here
```

### Getting API Keys

**GitHub Token:**
1. Go to GitHub → Settings → Developer settings → Personal access tokens
2. Generate new token with `repo` permissions
3. Copy token to `.env`

**OpenAI API Key:**
1. Visit [OpenAI API Keys](https://platform.openai.com/api-keys)
2. Create new API key
3. Copy key to `.env`

## 🧪 Test the System

```bash
# Activate environment
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Run tests
python -m pytest tests/ -v

# Start server  
set PYTHONPATH=. && python src/main.py  # Windows
export PYTHONPATH=. && python src/main.py  # Linux/Mac
```

## 📡 Test API Endpoint

**Health Check:**
```bash
curl http://localhost:8000/health
```

**Sample Task:**
```bash
curl -X POST http://localhost:8000/api/deploy \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "secret": "your_secret_key_123", 
    "task": "test-task-001",
    "round": 1,
    "nonce": "test-nonce-123",
    "brief": "Create a simple HTML page with Hello World",
    "checks": ["Repo has MIT license", "README.md is professional"],
    "evaluation_url": "https://httpbin.org/post",
    "attachments": []
  }'
```

## 🐳 Docker Deployment

```bash
# Build and run
docker-compose up --build

# Production mode
docker-compose --profile production up -d
```

## 📋 CLI Testing Tools

```bash
# Check server health
python cli.py health

# Test sample tasks
python cli.py test-task --task sum-of-sales --email test@example.com --secret your_secret

# Show available samples
python cli.py sample
```

## 🔍 Troubleshooting

**Import Errors:**
```bash
set PYTHONPATH=.  # Windows
export PYTHONPATH=.  # Linux/Mac
```

**Port Issues:**
- Change `PORT=8001` in `.env`
- Or kill process: `taskkill /f /im python.exe` (Windows)

**API Key Issues:**
- Verify GitHub token has `repo` permissions
- Check OpenAI API key has sufficient credits
- Ensure tokens are copied correctly to `.env`

## 📊 Expected Output

**Successful Deployment:**
```json
{
  "status": "success",
  "message": "Task processed successfully", 
  "task_id": "test-task-001",
  "round": 1
}
```

**Generated Repository:**
- Public GitHub repo created
- MIT LICENSE file
- Professional README.md
- Generated application files
- GitHub Pages enabled

**Evaluation Notification:**
- POST sent to evaluation_url
- Contains repo_url, commit_sha, pages_url
- Retries with exponential backoff if needed

---

## 🎯 Ready for Production!

Your LLM Code Deployment system is now ready to:
- ✅ Accept evaluation requests from instructors
- ✅ Generate applications using AI
- ✅ Deploy to GitHub Pages automatically  
- ✅ Send notifications with repo details
- ✅ Handle round 2 modification requests

**System Status: Fully Operational** 🚀