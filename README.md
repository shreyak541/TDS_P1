# LLM Code Deployment Project

This project implements an automated system for building, deploying, and updating web applications using LLM assistance. It's designed as part of an educational project where students build applications that can receive requests, generate code using AI, deploy to GitHub Pages, and handle automated evaluations.

## 🚀 Features

- **🔗 API Endpoint**: Accepts JSON POST requests with application briefs and requirements
- **🤖 LLM Integration**: Uses OpenAI GPT models to generate complete web applications
- **📦 GitHub Integration**: Automatically creates repositories and deploys to GitHub Pages
- **📊 Evaluation System**: Sends deployment notifications and handles automated testing feedback
- **🔄 Revision Support**: Updates applications based on round 2 evaluation feedback
- **🔒 Security**: Secret validation and error handling with retry logic

## 📁 Project Structure

```
├── src/
│   ├── api/           # API endpoint handlers and request processing
│   ├── llm/           # LLM integration for code generation
│   ├── github/        # GitHub repository operations and Pages deployment
│   ├── evaluation/    # Evaluation endpoint notifications with retry logic
│   └── utils/         # Logging and utility functions
├── config/            # Configuration and settings management
├── templates/         # Sample task templates for testing
├── tests/             # Comprehensive test suite
├── cli.py             # Command-line interface for testing
├── docker-compose.yml # Docker deployment configuration
└── requirements.txt   # Python dependencies
```

## ⚡ Quick Start

### Option 1: Automated Setup (Recommended)

**Windows:**
```bash
setup.bat
```

**Linux/Mac:**
```bash
chmod +x setup.sh
./setup.sh
```

### Option 2: Manual Setup

1. **Clone and setup environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

2. **Configure environment variables:**
```bash
cp .env.example .env
# Edit .env with your actual credentials
```

3. **Run the application:**
```bash
python src/main.py
```

## 🔧 Configuration

Create a `.env` file with the following variables:

```bash
# Required
SECRET_KEY=your_unique_secret_key_here
GITHUB_TOKEN=ghp_your_github_personal_access_token
GITHUB_USERNAME=your_github_username
LLM_API_KEY=sk-your_openai_api_key

# Optional
LLM_MODEL=gpt-4
PORT=8000
DEBUG=false
```

### Setting up GitHub Token

1. Go to GitHub → Settings → Developer settings → Personal access tokens
2. Generate new token with these permissions:
   - `repo` (full repository access)
   - `workflow` (for GitHub Actions)
3. Copy the token to your `.env` file

### Setting up OpenAI API Key

1. Go to [OpenAI API Keys](https://platform.openai.com/api-keys)
2. Create new API key
3. Copy the key to your `.env` file

## 📡 API Usage

### Health Check
```bash
GET /health
```

### Deploy Application
```bash
POST /api/deploy
Content-Type: application/json

{
  "email": "student@example.com",
  "secret": "your_secret_key",
  "task": "unique-task-id",
  "round": 1,
  "nonce": "unique-nonce",
  "brief": "Create a web page that displays 'Hello World'",
  "checks": [
    "Repo has MIT license",
    "README.md is professional",
    "Page displays 'Hello World'"
  ],
  "evaluation_url": "https://your-evaluation-server.com/notify",
  "attachments": []
}
```

## 🧪 Testing

### Run Test Suite
```bash
python -m pytest tests/ -v
```

### Test with CLI Tool
```bash
# Check server health
python cli.py health

# Test sample tasks
python cli.py test-task --task sum-of-sales --email test@example.com --secret your_secret

# View available sample tasks
python cli.py sample

# Submit custom task
python cli.py submit --file custom_task.json
```

### Sample Task Templates

The project includes several sample tasks:

- **sum-of-sales**: Calculate sum from CSV data
- **markdown-to-html**: Convert Markdown to HTML with syntax highlighting
- **github-user-info**: Fetch GitHub user information via API

## 🐳 Docker Deployment

### Development
```bash
docker-compose up --build
```

### Production
```bash
docker-compose --profile production up -d
```

## 🔄 How It Works

1. **Request Processing**: Server receives POST request with application brief
2. **Code Generation**: LLM generates HTML/CSS/JavaScript based on requirements
3. **Repository Creation**: GitHub repo is created with generated code
4. **Pages Deployment**: GitHub Pages is enabled for instant deployment
5. **Evaluation Notification**: Server notifies evaluation endpoint with repo details
6. **Round 2 Updates**: System handles modification requests and redeployments

## 📊 Evaluation Criteria

Generated applications are evaluated on:

- **Repository Structure**: MIT license, professional README.md
- **Code Quality**: Clean, functional, well-documented code
- **Functionality**: Meets all specified requirements and passes checks
- **Deployment**: Successfully deployed and accessible via GitHub Pages

## 🛠️ Development

### Project Architecture

- **Flask API**: Lightweight web framework for HTTP endpoints
- **OpenAI Integration**: GPT-4 for intelligent code generation
- **PyGithub**: GitHub API integration for repository management
- **Requests**: HTTP client for evaluation notifications with retry logic
- **Pytest**: Comprehensive testing framework

### Contributing

1. Fork the repository
2. Create feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit pull request

## 🔍 Troubleshooting

### Common Issues

**"Import could not be resolved" errors:**
- Set `PYTHONPATH` environment variable to project root
- Or run with: `PYTHONPATH=. python src/main.py`

**GitHub API rate limiting:**
- Ensure you're using a personal access token
- Check token permissions include `repo` scope

**OpenAI API errors:**
- Verify API key is correct and has sufficient credits
- Check model availability (gpt-4 requires appropriate subscription)

**Port already in use:**
- Change PORT in `.env` file
- Or kill existing process: `lsof -ti:8000 | xargs kill -9`

### Debug Mode

Enable debug logging:
```bash
DEBUG=true python src/main.py
```

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details.

## 🙋‍♂️ Support

For questions or issues:
1. Check the troubleshooting section above
2. Review the test files for usage examples
3. Check server logs in `logs/` directory
4. Open an issue with detailed error information

---

*Built with ❤️ for educational purposes in the LLM Code Deployment project.*